using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Model;
using Newtonsoft.Json;
using UnityEngine;

namespace Graffiti
{
    internal sealed class GraffitiEntry
    {
        [JsonProperty("id")] public string Id { get; set; }
        [JsonProperty("file")] public string File { get; set; }
        [JsonProperty("name")] public string Name { get; set; }
        [JsonProperty("category")] public string Category { get; set; }
        [JsonProperty("role")] public string Role { get; set; }       // "primary", "wholecar", "end2end", "accent", "both", "scribble"
        [JsonProperty("weight")] public int Weight { get; set; } = 10;
        [JsonProperty("aspect")] public float Aspect { get; set; } = 2.0f;

        [JsonIgnore] public string FullPath { get; set; }
        [JsonIgnore] public bool IsCustom { get; set; }
    }

    internal sealed class CarPanelDef
    {
        [JsonProperty("carType")] public string CarType;
        [JsonProperty("x")] public float X;
        [JsonProperty("yMin")] public float YMin;
        [JsonProperty("yMax")] public float YMax;
        [JsonProperty("zMin")] public float ZMin;
        [JsonProperty("zMax")] public float ZMax;
        [JsonProperty("depth")] public float Depth = 0.5f;
        [JsonProperty("doorHalf")] public float DoorHalf;
        [JsonProperty("symmetric")] public bool Symmetric = true;
        [JsonProperty("angleFade")] public float AngleFade = 55f;

        public float Height => Mathf.Max(0.2f, YMax - YMin);
        public float Length => Mathf.Max(0.5f, ZMax - ZMin);
        public float CenterY => (YMin + YMax) * 0.5f;
        public float CenterZ => (ZMin + ZMax) * 0.5f;
    }

    internal static class GraffitiCatalog
    {
        public const string CustomCategory = "Custom";

        // Main built-in artwork categories (toggled under Allowed Styles in Settings)
        public static readonly string[] CategoryOrder =
        {
            "End-to-Ends",
            "Wholecars",
            "Wildstyle",
            "Throw-Ups",
            "Rollers",
            "Characters",
            "Monikers",
            "Tags & Slogans",
            "Stencils & Buffs",
        };

        // All browsable categories in the picker (including Custom & Scribbles)
        public static readonly string[] PickerCategoryOrder =
        {
            "End-to-Ends",
            "Wholecars",
            "Custom",
            "Wildstyle",
            "Throw-Ups",
            "Rollers",
            "Characters",
            "Monikers",
            "Tags & Slogans",
            "Stencils & Buffs",
            "Scribbles",
        };

        private static readonly string[] CustomSubfolders =
        {
            "End-to-Ends",
            "Wholecars",
            "Burners",
            "Monikers",
            "Scribbles",
        };

        private static readonly List<GraffitiEntry> AllEntries = new List<GraffitiEntry>();
        private static readonly List<GraffitiEntry> ScribbleEntries = new List<GraffitiEntry>();
        private static readonly List<GraffitiEntry> MainEntries = new List<GraffitiEntry>();
        private static readonly Dictionary<string, GraffitiEntry> ById = new Dictionary<string, GraffitiEntry>(StringComparer.OrdinalIgnoreCase);
        private static readonly Dictionary<string, CarPanelDef> Panels = new Dictionary<string, CarPanelDef>(StringComparer.OrdinalIgnoreCase);

        private static string _modDirectory;

        public static IReadOnlyList<GraffitiEntry> All => AllEntries;
        public static IReadOnlyList<GraffitiEntry> Scribbles => ScribbleEntries;
        public static string PrimaryCustomDirectory { get; private set; }
        public static string ModCustomDirectory { get; private set; }
        public static int CustomMainCount { get; private set; }
        public static int CustomScribbleCount { get; private set; }
        public static int CustomTotalCount => CustomMainCount + CustomScribbleCount;

        public static void Load(string modDirectory)
        {
            _modDirectory = modDirectory;
            AllEntries.Clear();
            ScribbleEntries.Clear();
            MainEntries.Clear();
            ById.Clear();
            Panels.Clear();
            CustomMainCount = 0;
            CustomScribbleCount = 0;

            PrimaryCustomDirectory = ResolvePrimaryCustomDirectory(modDirectory);
            ModCustomDirectory = Path.Combine(modDirectory, "Custom");
            EnsureCustomFoldersCreated(PrimaryCustomDirectory);

            string catalogPath = Path.Combine(modDirectory, "Catalog.json");
            if (File.Exists(catalogPath))
            {
                try
                {
                    var list = JsonConvert.DeserializeObject<List<GraffitiEntry>>(File.ReadAllText(catalogPath));
                    if (list != null)
                    {
                        foreach (GraffitiEntry e in list)
                        {
                            if (string.IsNullOrEmpty(e?.Id))
                                continue;
                            AllEntries.Add(e);
                            ById[e.Id] = e;
                            if (string.Equals(e.Role, "scribble", StringComparison.OrdinalIgnoreCase))
                                ScribbleEntries.Add(e);
                            else
                                MainEntries.Add(e);
                        }
                    }
                }
                catch (Exception ex)
                {
                    ModEntry.Log?.Error("Graffiti: failed reading Catalog.json: " + ex.Message);
                }
            }

            string panelsPath = Path.Combine(modDirectory, "CarPanels.json");
            if (File.Exists(panelsPath))
            {
                try
                {
                    var dict = JsonConvert.DeserializeObject<Dictionary<string, CarPanelDef>>(File.ReadAllText(panelsPath));
                    if (dict != null)
                    {
                        foreach (var kv in dict)
                            Panels[kv.Key] = kv.Value;
                    }
                }
                catch (Exception ex)
                {
                    ModEntry.Log?.Error("Graffiti: failed reading CarPanels.json: " + ex.Message);
                }
            }

            LoadCustomEntries();

            ModEntry.Log?.Info(
                $"Graffiti: loaded {AllEntries.Count} overlays ({MainEntries.Count} main + {ScribbleEntries.Count} scribbles, including {CustomTotalCount} custom) and {Panels.Count} car panel layouts.");
        }

        // Rescans Documents/Railroader/GraffitiCustom and Mods/Graffiti/Custom live without restarting!
        public static int ReloadCustom()
        {
            if (string.IsNullOrEmpty(_modDirectory))
                return 0;

            GraffitiImages.ClearCustomCache();

            // Strip previous custom entries while preserving all built-in entries
            for (int i = AllEntries.Count - 1; i >= 0; i--)
            {
                if (AllEntries[i].IsCustom)
                {
                    ById.Remove(AllEntries[i].Id);
                    AllEntries.RemoveAt(i);
                }
            }
            MainEntries.RemoveAll(e => e.IsCustom);
            ScribbleEntries.RemoveAll(e => e.IsCustom);
            CustomMainCount = 0;
            CustomScribbleCount = 0;

            EnsureCustomFoldersCreated(PrimaryCustomDirectory);
            LoadCustomEntries();

            ModEntry.Log?.Info($"Graffiti: reloaded {CustomTotalCount} custom overlays ({CustomMainCount} main + {CustomScribbleCount} scribbles).");
            GraffitiManager.RefreshAllCars();
            return CustomTotalCount;
        }

        private static string ResolvePrimaryCustomDirectory(string modDirectory)
        {
            try
            {
                // <Documents>/Railroader/Mods/Graffiti -> <Documents>/Railroader/GraffitiCustom
                DirectoryInfo modDir = new DirectoryInfo(modDirectory);
                DirectoryInfo modsDir = modDir.Parent;
                DirectoryInfo railroaderDir = modsDir?.Parent;
                if (railroaderDir != null && railroaderDir.Exists)
                    return Path.Combine(railroaderDir.FullName, "GraffitiCustom");
            }
            catch (Exception)
            {
            }

            string docs = Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments);
            return Path.Combine(docs, "Railroader", "GraffitiCustom");
        }

        private static void EnsureCustomFoldersCreated(string rootDir)
        {
            if (string.IsNullOrEmpty(rootDir))
                return;
            try
            {
                Directory.CreateDirectory(rootDir);
                foreach (string sub in CustomSubfolders)
                    Directory.CreateDirectory(Path.Combine(rootDir, sub));

                string guidePath = Path.Combine(rootDir, "HOW_TO_ADD_CUSTOM_ART.txt");
                if (!File.Exists(guidePath))
                {
                    File.WriteAllText(guidePath,
                        "GRAFFITI MOD - CUSTOM OVERLAYS GUIDE\r\n" +
                        "====================================\r\n\r\n" +
                        "Drop transparent PNG images into any folder here, then click 'Reload Custom'\r\n" +
                        "in the in-game Graffiti window (no restart or JSON editing needed!).\r\n" +
                        "Files placed here survive mod updates.\r\n\r\n" +
                        "SUBFOLDERS (choose how each image scales on railcars):\r\n" +
                        "  End-to-Ends/  Full-car-length ground-reach strips (~3.5:1 to 4.5:1, e.g. 1600x420).\r\n" +
                        "                Align art flush to the BOTTOM edge so it sits cleanly on the car sill.\r\n" +
                        "  Wholecars/    Full-height sill-to-eave murals (~2.8:1 to 3.5:1, e.g. 1600x520).\r\n" +
                        "  Burners/      Mid-size pieces, wildstyle, throw-ups, rollers, characters (~2:1, e.g. 1024x480).\r\n" +
                        "  Monikers/     Secondary chalk monikers, slogans & side accents (~1.5:1 to 2:1, e.g. 720x440).\r\n" +
                        "  Scribbles/    Small corner crew tags & symbols (~1.3:1 to 1.8:1, e.g. 380x240).\r\n" +
                        "                Automatically scattered up to 5 per side with subtle organic tilt!\r\n\r\n" +
                        "IMAGE FORMAT TIPS:\r\n" +
                        "  - Format: 32-bit RGBA PNG or 8-bit indexed PNG with transparent background (.png).\r\n" +
                        "            (.jpg/.jpeg also load for opaque full-panel banners, though PNG is recommended.)\r\n" +
                        "  - Borders: Leave ~6-10 px of transparent padding on the left, right, and top edges\r\n" +
                        "             so decal clamping never smears edge pixels. Keep the bottom flush (~2 px).\r\n" +
                        "  - Max size: 2048 px wide is plenty crisp while keeping VRAM light.\r\n");
                }
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Warning("Graffiti: could not create custom folder " + rootDir + ": " + ex.Message);
            }
        }

        private static void LoadCustomEntries()
        {
            var seenIds = new HashSet<string>(ById.Keys, StringComparer.OrdinalIgnoreCase);
            ScanCustomRoot(PrimaryCustomDirectory, "user", seenIds);
            if (!string.Equals(ModCustomDirectory, PrimaryCustomDirectory, StringComparison.OrdinalIgnoreCase))
                ScanCustomRoot(ModCustomDirectory, "mod", seenIds);
        }

        private static void ScanCustomRoot(string rootDir, string prefix, HashSet<string> seenIds)
        {
            if (string.IsNullOrEmpty(rootDir) || !Directory.Exists(rootDir))
                return;

            string[] files;
            try
            {
                files = Directory.GetFiles(rootDir, "*.*", SearchOption.AllDirectories);
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Warning("Graffiti: error scanning custom folder " + rootDir + ": " + ex.Message);
                return;
            }

            Array.Sort(files, StringComparer.OrdinalIgnoreCase);

            foreach (string fullPath in files)
            {
                string ext = Path.GetExtension(fullPath);
                if (!string.Equals(ext, ".png", StringComparison.OrdinalIgnoreCase)
                    && !string.Equals(ext, ".jpg", StringComparison.OrdinalIgnoreCase)
                    && !string.Equals(ext, ".jpeg", StringComparison.OrdinalIgnoreCase))
                    continue;

                string rel = fullPath.Substring(rootDir.Length).TrimStart(Path.DirectorySeparatorChar, Path.AltDirectorySeparatorChar);
                string relNorm = rel.Replace('\\', '/');
                string relNoExt = Path.ChangeExtension(relNorm, null) ?? relNorm;
                string id = "custom/" + prefix + "/" + relNoExt.ToLowerInvariant();
                if (seenIds.Contains(id))
                    continue;

                TryReadImageDimensions(fullPath, out int w, out int h);
                float aspect = w > 0 && h > 0 ? Mathf.Clamp((float)w / h, 0.35f, 8.0f) : 2.0f;

                string topFolder = relNorm.Contains("/") ? relNorm.Substring(0, relNorm.IndexOf('/')) : "";
                string role = InferCustomRole(topFolder, Path.GetFileNameWithoutExtension(fullPath), w, h, aspect, out string roleBadge);
                string prettyName = PrettifyFilename(Path.GetFileNameWithoutExtension(fullPath)) + roleBadge;

                var entry = new GraffitiEntry
                {
                    Id = id,
                    File = relNorm,
                    Name = prettyName,
                    Category = CustomCategory,
                    Role = role,
                    Weight = 18,
                    Aspect = (float)Math.Round(aspect, 3),
                    FullPath = fullPath,
                    IsCustom = true,
                };

                seenIds.Add(id);
                AllEntries.Add(entry);
                ById[id] = entry;
                if (role == "scribble")
                {
                    ScribbleEntries.Add(entry);
                    CustomScribbleCount++;
                }
                else
                {
                    MainEntries.Add(entry);
                    CustomMainCount++;
                }
            }
        }

        private static string InferCustomRole(string folder, string stem, int w, int h, float aspect, out string badge)
        {
            string f = (folder ?? "").Trim().ToLowerInvariant();
            string s = (stem ?? "").Trim().ToLowerInvariant();

            if (f == "wholecars" || f == "wholecar" || f == "wc")
            {
                badge = " [Wholecar]";
                return "wholecar";
            }
            if (f == "end-to-ends" || f == "end2ends" || f == "end2end" || f == "e2e")
            {
                badge = " [E2E]";
                return "end2end";
            }
            if (f == "scribbles" || f == "scribble" || f == "tags" || f == "sc")
            {
                badge = " [Scribble]";
                return "scribble";
            }
            if (f == "monikers" || f == "moniker" || f == "accents" || f == "accent" || f == "stencils")
            {
                badge = " [Moniker]";
                return "accent";
            }
            if (f == "characters" || f == "character" || f == "chars")
            {
                badge = " [Char]";
                return "both";
            }
            if (f == "burners" || f == "wildstyle" || f == "throw-ups" || f == "throwups" || f == "rollers")
            {
                badge = " [Burner]";
                return "primary";
            }

            // Loose file directly inside GraffitiCustom/ — infer smartly from filename & dimensions!
            if (s.Contains("wholecar") || s.StartsWith("wc_"))
            {
                badge = " [Wholecar]";
                return "wholecar";
            }
            if (s.Contains("scribble") || s.StartsWith("sc_") || (w > 0 && h > 0 && Math.Max(w, h) <= 420))
            {
                badge = " [Scribble]";
                return "scribble";
            }
            if (s.Contains("e2e") || aspect >= 2.65f)
            {
                badge = " [E2E]";
                return "end2end";
            }
            if (s.Contains("moniker") || s.StartsWith("mk_"))
            {
                badge = " [Moniker]";
                return "accent";
            }
            badge = "";
            return "primary";
        }

        private static string PrettifyFilename(string stem)
        {
            if (string.IsNullOrWhiteSpace(stem))
                return "Custom Overlay";
            var sb = new StringBuilder(stem.Length);
            bool newWord = true;
            for (int i = 0; i < stem.Length; i++)
            {
                char ch = stem[i];
                if (ch == '_' || ch == '-')
                {
                    sb.Append(' ');
                    newWord = true;
                }
                else
                {
                    sb.Append(newWord ? char.ToUpperInvariant(ch) : ch);
                    newWord = ch == ' ';
                }
            }
            return sb.ToString().Trim();
        }

        // Fast header-only dimension peek for PNG (24-byte IHDR) and JPEG (SOF0/SOF2) — zero pixel decode!
        private static bool TryReadImageDimensions(string path, out int width, out int height)
        {
            width = 0;
            height = 0;
            try
            {
                using (var fs = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite))
                {
                    byte[] hdr = new byte[24];
                    int read = fs.Read(hdr, 0, 24);
                    if (read >= 24 && hdr[0] == 0x89 && hdr[1] == 0x50 && hdr[2] == 0x4E && hdr[3] == 0x47)
                    {
                        width = (hdr[16] << 24) | (hdr[17] << 16) | (hdr[18] << 8) | hdr[19];
                        height = (hdr[20] << 24) | (hdr[21] << 16) | (hdr[22] << 8) | hdr[23];
                        return width > 0 && height > 0;
                    }
                    // JPEG SOF scan
                    if (read >= 2 && hdr[0] == 0xFF && hdr[1] == 0xD8)
                    {
                        fs.Position = 2;
                        while (fs.Position < fs.Length - 8)
                        {
                            int b = fs.ReadByte();
                            if (b != 0xFF) continue;
                            int marker = fs.ReadByte();
                            while (marker == 0xFF) marker = fs.ReadByte();
                            if (marker == 0xD9 || marker == 0xDA) break;
                            int segLen = (fs.ReadByte() << 8) | fs.ReadByte();
                            if (segLen < 2) break;
                            if (marker == 0xC0 || marker == 0xC1 || marker == 0xC2)
                            {
                                fs.ReadByte(); // precision
                                height = (fs.ReadByte() << 8) | fs.ReadByte();
                                width = (fs.ReadByte() << 8) | fs.ReadByte();
                                return width > 0 && height > 0;
                            }
                            fs.Position += segLen - 2;
                        }
                    }
                }
            }
            catch (Exception)
            {
            }
            return false;
        }

        public static void Unload()
        {
            AllEntries.Clear();
            ScribbleEntries.Clear();
            MainEntries.Clear();
            ById.Clear();
            Panels.Clear();
            CustomMainCount = 0;
            CustomScribbleCount = 0;
            _modDirectory = null;
        }

        public static GraffitiEntry Find(string id)
        {
            if (string.IsNullOrEmpty(id))
                return null;
            return ById.TryGetValue(id, out GraffitiEntry e) ? e : null;
        }

        public static List<GraffitiEntry> ForCategory(string category, string searchQuery = null)
        {
            IEnumerable<GraffitiEntry> src = AllEntries;
            bool hasSearch = !string.IsNullOrWhiteSpace(searchQuery);
            string q = hasSearch ? searchQuery.Trim() : null;

            if (!string.IsNullOrEmpty(category) && !string.Equals(category, "All", StringComparison.OrdinalIgnoreCase))
                src = src.Where(e => string.Equals(e.Category, category, StringComparison.OrdinalIgnoreCase));

            if (hasSearch)
            {
                src = src.Where(e =>
                    (e.Name != null && e.Name.IndexOf(q, StringComparison.OrdinalIgnoreCase) >= 0) ||
                    (e.Id != null && e.Id.IndexOf(q, StringComparison.OrdinalIgnoreCase) >= 0) ||
                    (e.Category != null && e.Category.IndexOf(q, StringComparison.OrdinalIgnoreCase) >= 0));
            }

            return src.ToList();
        }

        public static CarPanelDef PanelFor(Car car)
        {
            if (car == null)
                return null;
            string ident = car.DefinitionInfo.Identifier;
            if (!string.IsNullOrEmpty(ident) && Panels.TryGetValue(ident, out CarPanelDef known))
                return known;

            return MeasureFallbackPanel(car);
        }

        private static CarPanelDef MeasureFallbackPanel(Car car)
        {
            float halfLen = Mathf.Max(2.5f, (car.carLength > 1f ? car.carLength : 12f) * 0.44f);
            float sideX = 1.45f;
            float yMin = 1.0f;
            float yMax = 3.2f;

            if (car.BodyTransform != null)
            {
                bool found = false;
                Bounds localBounds = default;
                Matrix4x4 inv = car.BodyTransform.worldToLocalMatrix;
                foreach (Renderer r in car.BodyTransform.GetComponentsInChildren<Renderer>(false))
                {
                    if (r == null || r.forceRenderingOff)
                        continue;
                    string n = r.gameObject.name;
                    if (n.IndexOf("truck", StringComparison.OrdinalIgnoreCase) >= 0
                        || n.IndexOf("wheel", StringComparison.OrdinalIgnoreCase) >= 0
                        || n.IndexOf("coupler", StringComparison.OrdinalIgnoreCase) >= 0)
                        continue;
                    Bounds b = r.bounds;
                    if (b.size.sqrMagnitude < 0.01f)
                        continue;
                    Vector3 c = inv.MultiplyPoint3x4(b.center);
                    Vector3 ext = b.extents;
                    var lb = new Bounds(c, ext * 2f);
                    if (!found)
                    {
                        localBounds = lb;
                        found = true;
                    }
                    else
                    {
                        localBounds.Encapsulate(lb);
                    }
                }
                if (found)
                {
                    sideX = Mathf.Clamp(localBounds.extents.x, 0.4f, 1.65f);
                    yMin = Mathf.Clamp(localBounds.min.y + 0.25f, 0.75f, 2.0f);
                    yMax = Mathf.Clamp(localBounds.max.y - 0.25f, yMin + 0.35f, 4.1f);
                    halfLen = Mathf.Clamp(localBounds.extents.z - 0.45f, 1.5f, 11.0f);
                }
            }

            if (car.CarType.IsFlat)
            {
                yMin = 0.85f;
                yMax = 1.20f;
            }
            else if (car.CarType.IsCoach || car.CarType.IsCaboose)
            {
                yMin = 1.05f;
                yMax = 2.02f;
            }

            return new CarPanelDef
            {
                CarType = (string)car.CarType,
                X = sideX,
                YMin = yMin,
                YMax = yMax,
                ZMin = -halfLen,
                ZMax = halfLen,
                Depth = car.CarType.IsTank ? 0.90f : 0.50f,
                DoorHalf = 0f,
                Symmetric = true,
                AngleFade = car.CarType.IsTank ? 78f : 55f,
            };
        }

        // Picks a weighted random small yard scribble / crew tag / street symbol (respecting Custom settings).
        public static GraffitiEntry PickRandomScribble(System.Random rng, HashSet<string> usedIds = null, bool includeCustom = true, bool customOnly = false)
        {
            if (ScribbleEntries.Count == 0)
                return null;

            bool useCustomOnly = customOnly && CustomScribbleCount > 0;
            var pool = new List<GraffitiEntry>(ScribbleEntries.Count);
            int totalWeight = 0;

            foreach (GraffitiEntry e in ScribbleEntries)
            {
                if (useCustomOnly && !e.IsCustom) continue;
                if (!useCustomOnly && !includeCustom && e.IsCustom) continue;
                if (usedIds != null && usedIds.Contains(e.Id)) continue;
                int w = Math.Max(1, e.Weight);
                pool.Add(e);
                totalWeight += w;
            }

            if (pool.Count == 0)
            {
                foreach (GraffitiEntry e in ScribbleEntries)
                {
                    if (useCustomOnly && !e.IsCustom) continue;
                    if (!useCustomOnly && !includeCustom && e.IsCustom) continue;
                    int w = Math.Max(1, e.Weight);
                    pool.Add(e);
                    totalWeight += w;
                }
            }
            if (pool.Count == 0)
                return null;

            int roll = rng.Next(totalWeight);
            int acc = 0;
            for (int i = 0; i < pool.Count; i++)
            {
                acc += Math.Max(1, pool[i].Weight);
                if (roll < acc)
                    return pool[i];
            }
            return pool[pool.Count - 1];
        }

        // Picks a weighted random main/accent overlay appropriate for the slot & car shape.
        public static GraffitiEntry PickRandom(
            System.Random rng,
            CarPanelDef panel,
            bool accentSlot,
            HashSet<string> allowedCategories,
            string excludeId = null,
            bool includeCustom = true,
            bool customOnly = false)
        {
            List<GraffitiEntry> source = MainEntries.Count > 0 ? MainEntries : AllEntries;
            if (source.Count == 0)
                return null;

            bool useCustomOnly = customOnly && CustomMainCount > 0;
            bool skinny = panel != null && panel.Height < 0.65f;
            bool narrow = panel != null && panel.Length < 3.0f;

            var pool = new List<GraffitiEntry>();
            var weights = new List<int>();
            int totalWeight = 0;

            foreach (GraffitiEntry e in source)
            {
                if (e.Id == excludeId)
                    continue;
                if (useCustomOnly)
                {
                    if (!e.IsCustom)
                        continue;
                }
                else if (e.IsCustom)
                {
                    if (!includeCustom)
                        continue;
                }
                else
                {
                    if (allowedCategories != null && allowedCategories.Count > 0 && !allowedCategories.Contains(e.Category))
                        continue;
                }

                int w = Math.Max(1, e.Weight);
                if (accentSlot)
                {
                    if (e.Role == "wholecar" || e.Role == "end2end")
                        continue;
                    if (e.Role == "accent")
                        w *= 3;
                    else if (e.Role == "both")
                        w *= 2;
                    else
                        w = Math.Max(1, w / 4);
                }
                else
                {
                    if (skinny && e.Aspect < 1.5f)
                        w = Math.Max(1, w / 5);
                    if (narrow && (e.Role == "wholecar" || e.Role == "end2end"))
                        continue;
                    if (!narrow && e.Role == "end2end")
                        w *= 2;
                    if (e.Role == "accent" && !skinny && !narrow)
                        w = Math.Max(1, w / 3);
                }

                pool.Add(e);
                weights.Add(w);
                totalWeight += w;
            }

            if (pool.Count == 0)
            {
                foreach (GraffitiEntry e in source)
                {
                    if (e.Id == excludeId) continue;
                    if (useCustomOnly && !e.IsCustom) continue;
                    if (!useCustomOnly && e.IsCustom && !includeCustom) continue;
                    if (!useCustomOnly && !e.IsCustom && allowedCategories != null && allowedCategories.Count > 0 && !allowedCategories.Contains(e.Category))
                        continue;
                    int w = Math.Max(1, e.Weight);
                    pool.Add(e);
                    weights.Add(w);
                    totalWeight += w;
                }
            }
            if (pool.Count == 0)
                return accentSlot ? null : source[rng.Next(source.Count)];

            int roll = rng.Next(totalWeight);
            int acc = 0;
            for (int i = 0; i < pool.Count; i++)
            {
                acc += weights[i];
                if (roll < acc)
                    return pool[i];
            }
            return pool[pool.Count - 1];
        }
    }
}

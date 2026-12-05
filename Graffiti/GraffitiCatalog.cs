using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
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
        // Main artwork categories (toggled under Allowed Styles in Settings)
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

        // All browsable categories including Yard Scribbles
        public static readonly string[] PickerCategoryOrder =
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
            "Scribbles",
        };

        private static readonly List<GraffitiEntry> AllEntries = new List<GraffitiEntry>();
        private static readonly List<GraffitiEntry> ScribbleEntries = new List<GraffitiEntry>();
        private static readonly List<GraffitiEntry> MainEntries = new List<GraffitiEntry>();
        private static readonly Dictionary<string, GraffitiEntry> ById = new Dictionary<string, GraffitiEntry>(StringComparer.OrdinalIgnoreCase);
        private static readonly Dictionary<string, CarPanelDef> Panels = new Dictionary<string, CarPanelDef>(StringComparer.OrdinalIgnoreCase);

        public static IReadOnlyList<GraffitiEntry> All => AllEntries;
        public static IReadOnlyList<GraffitiEntry> Scribbles => ScribbleEntries;

        public static void Load(string modDirectory)
        {
            AllEntries.Clear();
            ScribbleEntries.Clear();
            MainEntries.Clear();
            ById.Clear();
            Panels.Clear();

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

            ModEntry.Log?.Info($"Graffiti: loaded {AllEntries.Count} graffiti overlays ({MainEntries.Count} main + {ScribbleEntries.Count} scribbles) and {Panels.Count} car panel layouts.");
        }

        public static void Unload()
        {
            AllEntries.Clear();
            ScribbleEntries.Clear();
            MainEntries.Clear();
            ById.Clear();
            Panels.Clear();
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

            // When searching across "All", search all 1,000 entries; otherwise respect category filter.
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

            // Runtime mesh-bounds fallback for third-party / modded cars (e.g. Rio Grande Stock Cars).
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

        // Picks a random small yard scribble / crew tag / street symbol.
        public static GraffitiEntry PickRandomScribble(System.Random rng, HashSet<string> usedIds = null)
        {
            if (ScribbleEntries.Count == 0)
                return null;

            for (int attempt = 0; attempt < 12; attempt++)
            {
                GraffitiEntry cand = ScribbleEntries[rng.Next(ScribbleEntries.Count)];
                if (usedIds == null || !usedIds.Contains(cand.Id))
                    return cand;
            }
            return ScribbleEntries[rng.Next(ScribbleEntries.Count)];
        }

        // Picks a weighted random main/accent overlay appropriate for the slot & car shape.
        public static GraffitiEntry PickRandom(System.Random rng, CarPanelDef panel, bool accentSlot, HashSet<string> allowedCategories, string excludeId = null)
        {
            List<GraffitiEntry> source = MainEntries.Count > 0 ? MainEntries : AllEntries;
            if (source.Count == 0)
                return null;

            bool skinny = panel != null && panel.Height < 0.65f; // flatcar side sills
            bool narrow = panel != null && panel.Length < 3.0f;  // steam loco cabs

            var pool = new List<GraffitiEntry>();
            var weights = new List<int>();
            int totalWeight = 0;

            foreach (GraffitiEntry e in source)
            {
                if (e.Id == excludeId)
                    continue;
                if (allowedCategories != null && allowedCategories.Count > 0 && !allowedCategories.Contains(e.Category))
                    continue;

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
                    if (e.Id != excludeId && (allowedCategories == null || allowedCategories.Count == 0 || allowedCategories.Contains(e.Category)))
                    {
                        int w = Math.Max(1, e.Weight);
                        pool.Add(e);
                        weights.Add(w);
                        totalWeight += w;
                    }
                }
            }
            if (pool.Count == 0)
                return source[rng.Next(source.Count)];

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

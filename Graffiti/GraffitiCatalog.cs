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
        [JsonProperty("role")] public string Role { get; set; }       // "primary", "wholecar", "accent", "both"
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

        private static readonly List<GraffitiEntry> AllEntries = new List<GraffitiEntry>();
        private static readonly Dictionary<string, GraffitiEntry> ById = new Dictionary<string, GraffitiEntry>(StringComparer.OrdinalIgnoreCase);
        private static readonly Dictionary<string, CarPanelDef> Panels = new Dictionary<string, CarPanelDef>(StringComparer.OrdinalIgnoreCase);

        public static IReadOnlyList<GraffitiEntry> All => AllEntries;

        public static void Load(string modDirectory)
        {
            AllEntries.Clear();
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

            ModEntry.Log?.Info($"Graffiti: loaded {AllEntries.Count} graffiti overlays and {Panels.Count} car panel layouts.");
        }

        public static void Unload()
        {
            AllEntries.Clear();
            ById.Clear();
            Panels.Clear();
        }

        public static GraffitiEntry Find(string id)
        {
            if (string.IsNullOrEmpty(id))
                return null;
            return ById.TryGetValue(id, out GraffitiEntry e) ? e : null;
        }

        public static List<GraffitiEntry> ForCategory(string category)
        {
            if (string.IsNullOrEmpty(category) || category == "All")
                return new List<GraffitiEntry>(AllEntries);
            return AllEntries.Where(e => string.Equals(e.Category, category, StringComparison.OrdinalIgnoreCase)).ToList();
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
                    // Conservative local-space bounds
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

        // Picks a weighted random overlay appropriate for the slot & car shape.
        public static GraffitiEntry PickRandom(System.Random rng, CarPanelDef panel, bool accentSlot, HashSet<string> allowedCategories, string excludeId = null)
        {
            if (AllEntries.Count == 0)
                return null;

            bool skinny = panel != null && panel.Height < 0.65f; // flatcar side sills
            bool narrow = panel != null && panel.Length < 3.0f;  // steam loco cabs

            var pool = new List<GraffitiEntry>();
            int totalWeight = 0;

            foreach (GraffitiEntry e in AllEntries)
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
                        w = Math.Max(1, w / 5); // flatcar sills strongly prefer wide strips/tags/rollers
                    if (narrow && (e.Role == "wholecar" || e.Role == "end2end"))
                        continue; // steam loco cabs are short panels
                    if (!narrow && e.Role == "end2end")
                        w *= 2; // full-car-length ground-reach pieces are the classic freight look
                    if (e.Role == "accent" && !skinny && !narrow)
                        w = Math.Max(1, w / 3);
                }

                pool.Add(e);
                totalWeight += w;
            }

            if (pool.Count == 0)
            {
                // Fallback ignoring role/category constraints if user unchecked all matching categories
                foreach (GraffitiEntry e in AllEntries)
                {
                    if (e.Id != excludeId && (allowedCategories == null || allowedCategories.Count == 0 || allowedCategories.Contains(e.Category)))
                    {
                        pool.Add(e);
                        totalWeight += Math.Max(1, e.Weight);
                    }
                }
            }
            if (pool.Count == 0)
                return AllEntries[rng.Next(AllEntries.Count)];

            int roll = rng.Next(totalWeight);
            int acc = 0;
            foreach (GraffitiEntry e in pool)
            {
                int w = Math.Max(1, e.Weight);
                if (accentSlot)
                    w = e.Role == "accent" ? w * 3 : e.Role == "both" ? w * 2 : Math.Max(1, w / 4);
                else if (skinny && e.Aspect < 1.5f)
                    w = Math.Max(1, w / 5);
                else if (!narrow && e.Role == "end2end")
                    w *= 2;
                else if (e.Role == "accent" && !skinny && !narrow)
                    w = Math.Max(1, w / 3);
                acc += w;
                if (roll < acc)
                    return e;
            }
            return pool[pool.Count - 1];
        }
    }
}

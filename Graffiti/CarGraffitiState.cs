using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;
using Helpers;
using KeyValue.Runtime;
using Model;
using UnityEngine;

namespace Graffiti
{
    internal enum PlacementZone
    {
        Auto = 0,
        Full = 1,
        Center = 2,
        LeftPanel = 3,
        RightPanel = 4,
    }

    internal struct ScribbleSpec
    {
        public string Id;
        public float NormZ;   // -0.45 .. +0.45 fraction of panel Length from CenterZ
        public float NormY;   //  0.15 ..  0.88 fraction of panel Height from YMin
        public float Scale;   //  0.22 ..  0.38 fraction of panel Height
        public float RotDeg;  // -11 .. +11 degrees tilt in wall plane
        public float Opacity; //  0.55 .. 0.98
    }

    internal struct SideSpec
    {
        public string PrimaryId;
        public string AccentId;
        public PlacementZone Zone;
        public float Opacity;
        public float Reach; // 0 = Auto (standing ground-reach for E2E/burners, full for wholecars), else 0.35..1.00
        public int VariantSeed;
        public ScribbleSpec[] Scribbles;

        public int ScribbleCount => Scribbles?.Length ?? 0;
        public bool IsEmpty => string.IsNullOrEmpty(PrimaryId) && string.IsNullOrEmpty(AccentId) && ScribbleCount == 0;
    }

    // Per-car graffiti settings stored inside car.KeyValueObject under "graffiti",
    // so every car's tags & yard scribbles persist across saves and sync across multiplayer.
    internal readonly struct CarGraffitiState
    {
        public const string Key = "graffiti";
        private readonly Car _car;
        private readonly KeyValueProperties _p;

        // Well-spaced organic anchor positions across a railcar side:
        //   0..3 = upper-left & upper-right corners (like BAMC DB & CYFI on the Ozzy gondola!)
        //   4..5 = upper-center above ground-reach line
        //   6..7 = mid-height near end ladders
        //   8..9 = lower panels (used on clean cars with no main piece)
        private static readonly Vector2[] AnchorsUpper =
        {
            new Vector2(-0.41f, 0.84f),
            new Vector2(-0.26f, 0.84f),
            new Vector2( 0.41f, 0.84f),
            new Vector2( 0.26f, 0.84f),
            new Vector2(-0.09f, 0.85f),
            new Vector2( 0.09f, 0.85f),
            new Vector2(-0.43f, 0.56f),
            new Vector2( 0.43f, 0.56f),
        };

        private static readonly Vector2[] AnchorsAll =
        {
            new Vector2(-0.41f, 0.83f),
            new Vector2(-0.25f, 0.82f),
            new Vector2( 0.41f, 0.83f),
            new Vector2( 0.25f, 0.82f),
            new Vector2(-0.08f, 0.78f),
            new Vector2( 0.10f, 0.76f),
            new Vector2(-0.40f, 0.46f),
            new Vector2( 0.40f, 0.46f),
            new Vector2(-0.22f, 0.34f),
            new Vector2( 0.22f, 0.34f),
        };

        public CarGraffitiState(Car car)
        {
            _car = car;
            _p = car?.KeyValueObject != null ? new KeyValueProperties(car.KeyValueObject, Key) : default;
        }

        public bool Valid => _car != null && _car.KeyValueObject != null;
        public bool AuthorizedToWrite => Valid && _p.AuthorizedToWrite;

        // "" = follow global Auto/Manual setting, "manual" = explicit custom graffiti, "clean" = explicitly clean
        public string ModeOverride
        {
            get => Valid ? _p["mode"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["mode"] = Value.String(value ?? ""); }
        }

        public string RightPrimary
        {
            get => Valid ? _p["rp"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["rp"] = Value.String(value ?? ""); }
        }

        public string RightAccent
        {
            get => Valid ? _p["ra"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["ra"] = Value.String(value ?? ""); }
        }

        public PlacementZone RightZone
        {
            get => Valid ? (PlacementZone)Mathf.Clamp(_p["rz"].IntValueOrDefault(0), 0, 4) : PlacementZone.Auto;
            set { if (AuthorizedToWrite) _p["rz"] = Value.Int((int)value); }
        }

        public float RightOpacity
        {
            get => Valid ? Mathf.Clamp(_p["ro"].FloatValueOrDefault(0.94f), 0.25f, 1.0f) : 0.94f;
            set { if (AuthorizedToWrite) _p["ro"] = Value.Float(Mathf.Clamp(value, 0.25f, 1.0f)); }
        }

        public float RightReach
        {
            get => Valid ? Mathf.Clamp(_p["rh"].FloatValueOrDefault(0f), 0f, 1.0f) : 0f;
            set { if (AuthorizedToWrite) _p["rh"] = Value.Float(Mathf.Clamp(value, 0f, 1.0f)); }
        }

        public string RightScribblesRaw
        {
            get => Valid ? _p["rs"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["rs"] = Value.String(value ?? ""); }
        }

        public string LeftPrimary
        {
            get => Valid ? _p["lp"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["lp"] = Value.String(value ?? ""); }
        }

        public string LeftAccent
        {
            get => Valid ? _p["la"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["la"] = Value.String(value ?? ""); }
        }

        public PlacementZone LeftZone
        {
            get => Valid ? (PlacementZone)Mathf.Clamp(_p["lz"].IntValueOrDefault(0), 0, 4) : PlacementZone.Auto;
            set { if (AuthorizedToWrite) _p["lz"] = Value.Int((int)value); }
        }

        public float LeftOpacity
        {
            get => Valid ? Mathf.Clamp(_p["lo"].FloatValueOrDefault(0.94f), 0.25f, 1.0f) : 0.94f;
            set { if (AuthorizedToWrite) _p["lo"] = Value.Float(Mathf.Clamp(value, 0.25f, 1.0f)); }
        }

        public float LeftReach
        {
            get => Valid ? Mathf.Clamp(_p["lh"].FloatValueOrDefault(0f), 0f, 1.0f) : 0f;
            set { if (AuthorizedToWrite) _p["lh"] = Value.Float(Mathf.Clamp(value, 0f, 1.0f)); }
        }

        public string LeftScribblesRaw
        {
            get => Valid ? _p["ls"].StringValueOrDefault("") : "";
            set { if (AuthorizedToWrite) _p["ls"] = Value.String(value ?? ""); }
        }

        public void SetClean()
        {
            if (!AuthorizedToWrite)
                return;
            ModeOverride = "clean";
            RightPrimary = "";
            RightAccent = "";
            RightScribblesRaw = "";
            LeftPrimary = "";
            LeftAccent = "";
            LeftScribblesRaw = "";
            GraffitiManager.RefreshCar(_car);
        }

        public void ResetToAuto()
        {
            if (!AuthorizedToWrite)
                return;
            ModeOverride = "";
            RightPrimary = "";
            RightAccent = "";
            RightScribblesRaw = "";
            LeftPrimary = "";
            LeftAccent = "";
            LeftScribblesRaw = "";
            GraffitiManager.RefreshCar(_car);
        }

        public void Randomize(bool rightSide = true, bool leftSide = true, int? explicitSeed = null)
        {
            if (!AuthorizedToWrite)
                return;
            CarPanelDef panel = GraffitiCatalog.PanelFor(_car);
            HashSet<string> cats = GraffitiSettings.EnabledCategories;
            int seed = explicitSeed ?? (Environment.TickCount ^ StableHash(_car.id) ^ Guid.NewGuid().GetHashCode());
            var rng = new System.Random(seed);
            int maxSc = GraffitiSettings.MaxScribblesPerSide;
            int weather = GraffitiSettings.WeatheringPreset;
            var usedSc = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            ModeOverride = "manual";
            if (rightSide)
            {
                SideSpec r = RollSide(rng, panel, cats, GraffitiSettings.AccentChance, weather, null);
                RightPrimary = r.PrimaryId;
                RightAccent = r.AccentId;
                RightZone = r.Zone;
                RightOpacity = r.Opacity;
                RightReach = r.Reach;
                ScribbleSpec[] rSc = maxSc > 0 && rng.NextDouble() < Math.Max(0.45f, GraffitiSettings.ScribbleCoverage)
                    ? RollScribbles(rng, !string.IsNullOrEmpty(r.PrimaryId), maxSc, weather, usedSc)
                    : Array.Empty<ScribbleSpec>();
                RightScribblesRaw = SerializeScribbles(rSc);
            }
            if (leftSide)
            {
                SideSpec l = RollSide(rng, panel, cats, GraffitiSettings.AccentChance, weather, RightPrimary);
                LeftPrimary = l.PrimaryId;
                LeftAccent = l.AccentId;
                LeftZone = l.Zone;
                LeftOpacity = l.Opacity;
                LeftReach = l.Reach;
                ScribbleSpec[] lSc = maxSc > 0 && rng.NextDouble() < Math.Max(0.45f, GraffitiSettings.ScribbleCoverage)
                    ? RollScribbles(rng, !string.IsNullOrEmpty(l.PrimaryId), maxSc, weather, usedSc)
                    : Array.Empty<ScribbleSpec>();
                LeftScribblesRaw = SerializeScribbles(lSc);
            }
            GraffitiManager.RefreshCar(_car);
        }

        public void RerollScribbles()
        {
            if (!AuthorizedToWrite)
                return;
            Resolve(out SideSpec r, out SideSpec l);
            int maxSc = Math.Max(1, GraffitiSettings.MaxScribblesPerSide);
            int weather = GraffitiSettings.WeatheringPreset;
            var rng = new System.Random(Environment.TickCount ^ StableHash(_car.id) ^ Guid.NewGuid().GetHashCode());
            var used = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

            ModeOverride = "manual";
            RightPrimary = r.PrimaryId ?? "";
            RightAccent = r.AccentId ?? "";
            RightZone = r.Zone;
            RightOpacity = r.Opacity > 0.05f ? r.Opacity : 0.94f;
            RightReach = r.Reach;
            LeftPrimary = l.PrimaryId ?? "";
            LeftAccent = l.AccentId ?? "";
            LeftZone = l.Zone;
            LeftOpacity = l.Opacity > 0.05f ? l.Opacity : 0.94f;
            LeftReach = l.Reach;

            RightScribblesRaw = SerializeScribbles(RollScribbles(rng, !string.IsNullOrEmpty(RightPrimary), maxSc, weather, used));
            LeftScribblesRaw = SerializeScribbles(RollScribbles(rng, !string.IsNullOrEmpty(LeftPrimary), maxSc, weather, used));
            GraffitiManager.RefreshCar(_car);
        }

        public void ClearScribbles()
        {
            if (!AuthorizedToWrite)
                return;
            Resolve(out SideSpec r, out SideSpec l);
            ModeOverride = string.IsNullOrEmpty(r.PrimaryId) && string.IsNullOrEmpty(r.AccentId)
                && string.IsNullOrEmpty(l.PrimaryId) && string.IsNullOrEmpty(l.AccentId)
                ? "clean" : "manual";
            RightPrimary = r.PrimaryId ?? "";
            RightAccent = r.AccentId ?? "";
            RightZone = r.Zone;
            RightOpacity = r.Opacity > 0.05f ? r.Opacity : 0.94f;
            RightReach = r.Reach;
            RightScribblesRaw = "";
            LeftPrimary = l.PrimaryId ?? "";
            LeftAccent = l.AccentId ?? "";
            LeftZone = l.Zone;
            LeftOpacity = l.Opacity > 0.05f ? l.Opacity : 0.94f;
            LeftReach = l.Reach;
            LeftScribblesRaw = "";
            GraffitiManager.RefreshCar(_car);
        }

        public void MirrorRightToLeft()
        {
            if (!AuthorizedToWrite)
                return;
            Resolve(out SideSpec r, out _);
            ModeOverride = r.IsEmpty ? "clean" : "manual";
            RightPrimary = r.PrimaryId ?? "";
            RightAccent = r.AccentId ?? "";
            RightZone = r.Zone;
            RightOpacity = r.Opacity > 0.05f ? r.Opacity : 0.94f;
            RightReach = r.Reach;
            string scRaw = SerializeScribbles(r.Scribbles);
            RightScribblesRaw = scRaw;
            LeftPrimary = RightPrimary;
            LeftAccent = RightAccent;
            LeftZone = RightZone;
            LeftOpacity = RightOpacity;
            LeftReach = RightReach;
            LeftScribblesRaw = scRaw;
            GraffitiManager.RefreshCar(_car);
        }

        public void Resolve(out SideSpec right, out SideSpec left)
        {
            right = default;
            left = default;
            if (!Valid)
                return;

            string mode = ModeOverride;
            if (mode == "clean")
                return;

            if (mode == "manual")
            {
                int baseSeed = StableHash(_car.id ?? _car.DisplayName ?? "car");
                right = new SideSpec
                {
                    PrimaryId = RightPrimary,
                    AccentId = RightAccent,
                    Zone = RightZone,
                    Opacity = RightOpacity,
                    Reach = RightReach,
                    VariantSeed = baseSeed ^ 0x1357,
                    Scribbles = ParseScribbles(RightScribblesRaw),
                };
                left = new SideSpec
                {
                    PrimaryId = LeftPrimary,
                    AccentId = LeftAccent,
                    Zone = LeftZone,
                    Opacity = LeftOpacity,
                    Reach = LeftReach,
                    VariantSeed = baseSeed ^ 0x2468,
                    Scribbles = ParseScribbles(LeftScribblesRaw),
                };
                return;
            }

            // Inherit world Auto/Manual mode
            if (!GraffitiSettings.AutoEnabled || !GraffitiSettings.IsAutoEligible(_car))
                return;

            string carKey = (_car.id ?? _car.DisplayName ?? "car") + "#" + GraffitiSettings.WorldSeed;
            int weather = GraffitiSettings.WeatheringPreset;

            // 1. Main Graffiti roll (0% .. 100% controlled independently by AutoCoverage!)
            var mainRng = new System.Random(StableHash(carKey));
            float mainRoll = (float)mainRng.NextDouble();
            if (GraffitiSettings.AutoCoverage > 0.001f && mainRoll <= GraffitiSettings.AutoCoverage)
            {
                CarPanelDef panel = GraffitiCatalog.PanelFor(_car);
                HashSet<string> cats = GraffitiSettings.EnabledCategories;
                float accentChance = GraffitiSettings.AccentChance;

                // Realistic freight distribution: ~70% get both sides tagged, ~30% get one side
                int sideMode = mainRng.Next(100);
                if (sideMode < 85)
                    right = RollSide(mainRng, panel, cats, accentChance, weather, null);
                if (sideMode < 70 || sideMode >= 85)
                    left = RollSide(mainRng, panel, cats, accentChance, weather, right.PrimaryId);
            }

            // 2. Small Yard Scribbles roll (0% .. 100% controlled independently by ScribbleCoverage!)
            // Separate deterministic RNG so adjusting Main % never reshuffles scribbles and vice versa!
            int maxSc = GraffitiSettings.MaxScribblesPerSide;
            if (maxSc > 0 && GraffitiSettings.ScribbleCoverage > 0.001f && GraffitiCatalog.Scribbles.Count > 0)
            {
                var scRng = new System.Random(StableHash(carKey + "#scribbles"));
                float scRoll = (float)scRng.NextDouble();
                if (scRoll <= GraffitiSettings.ScribbleCoverage)
                {
                    var used = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                    int scSideMode = scRng.Next(100);
                    // ~75% both sides, ~25% one side
                    if (scSideMode < 88)
                        right.Scribbles = RollScribbles(scRng, !string.IsNullOrEmpty(right.PrimaryId), maxSc, weather, used);
                    if (scSideMode < 75 || scSideMode >= 88)
                        left.Scribbles = RollScribbles(scRng, !string.IsNullOrEmpty(left.PrimaryId), maxSc, weather, used);
                }
            }
        }

        public string Summary()
        {
            Resolve(out SideSpec r, out SideSpec l);
            string modeTag = ModeOverride == "manual" ? "Manual"
                : ModeOverride == "clean" ? "Clean (Locked)"
                : GraffitiSettings.AutoEnabled ? "Auto" : "Clean";
            if (r.IsEmpty && l.IsEmpty)
                return modeTag == "Auto" ? "Clean (Auto)" : modeTag;

            string rn = DescribeSide(r);
            string ln = DescribeSide(l);
            return $"{modeTag}  |  R: {rn}  /  L: {ln}";
        }

        private static string DescribeSide(SideSpec s)
        {
            if (s.IsEmpty)
                return "None";
            var parts = new List<string>(3);
            string p = ShortName(s.PrimaryId);
            string a = ShortName(s.AccentId);
            if (!string.IsNullOrEmpty(p)) parts.Add(p);
            if (!string.IsNullOrEmpty(a)) parts.Add(a);
            if (s.ScribbleCount > 0)
                parts.Add(s.ScribbleCount == 1 ? "1 scribble" : $"{s.ScribbleCount} scribbles");
            return string.Join(" + ", parts);
        }

        private static string ShortName(string id)
        {
            if (string.IsNullOrEmpty(id))
                return "";
            GraffitiEntry e = GraffitiCatalog.Find(id);
            if (e == null)
                return id;
            int idx = e.Name.IndexOf(" (", StringComparison.Ordinal);
            return idx > 0 ? e.Name.Substring(0, idx) : e.Name;
        }

        private static SideSpec RollSide(System.Random rng, CarPanelDef panel, HashSet<string> cats, float accentChance, int weatherPreset, string excludePrimary)
        {
            bool incCustom = GraffitiSettings.AutoIncludeCustom;
            bool customOnly = GraffitiSettings.AutoCustomOnly;
            GraffitiEntry primary = GraffitiCatalog.PickRandom(rng, panel, accentSlot: false, cats, excludeId: excludePrimary, includeCustom: incCustom, customOnly: customOnly);
            GraffitiEntry accent = null;
            bool isFullStrip = primary != null && (primary.Role == "wholecar" || primary.Role == "end2end");
            float effAccentChance = isFullStrip ? accentChance * 0.42f : accentChance;
            if (primary != null && primary.Role != "wholecar" && rng.NextDouble() < effAccentChance)
                accent = GraffitiCatalog.PickRandom(rng, panel, accentSlot: true, cats, excludeId: primary.Id, includeCustom: incCustom, customOnly: customOnly);

            PlacementZone zone;
            if (isFullStrip)
                zone = PlacementZone.Full;
            else if (panel != null && panel.DoorHalf > 0.2f && rng.NextDouble() < 0.25)
                zone = rng.Next(2) == 0 ? PlacementZone.LeftPanel : PlacementZone.RightPanel;
            else
                zone = PlacementZone.Full;

            float opacity = RollOpacity(rng, weatherPreset);

            return new SideSpec
            {
                PrimaryId = primary?.Id ?? "",
                AccentId = accent?.Id ?? "",
                Zone = zone,
                Opacity = opacity,
                Reach = 0f,
                VariantSeed = rng.Next(),
            };
        }

        private static ScribbleSpec[] RollScribbles(System.Random rng, bool hasPrimary, int maxPerSide, int weatherPreset, HashSet<string> usedIds)
        {
            int maxAllowed = Mathf.Clamp(maxPerSide, 0, GraffitiOverlayBehaviour.MaxScribbles);
            if (maxAllowed <= 0)
                return Array.Empty<ScribbleSpec>();

            // Roll 1..maxAllowed scribbles (weighted gently toward 1-3 so cars look authentic rather than overcrowded)
            int count = rng.Next(1, maxAllowed + 1);
            if (count > 2 && rng.NextDouble() < 0.35)
                count--;

            Vector2[] anchors = hasPrimary ? AnchorsUpper : AnchorsAll;
            // Fisher-Yates shuffle indices so scribbles never collide on the same anchor!
            int[] order = new int[anchors.Length];
            for (int i = 0; i < order.Length; i++) order[i] = i;
            for (int i = order.Length - 1; i > 0; i--)
            {
                int j = rng.Next(i + 1);
                int tmp = order[i]; order[i] = order[j]; order[j] = tmp;
            }

            bool incCustom = GraffitiSettings.AutoIncludeCustom;
            bool customOnly = GraffitiSettings.AutoCustomOnly;
            var list = new List<ScribbleSpec>(count);
            for (int i = 0; i < count && i < order.Length; i++)
            {
                GraffitiEntry entry = GraffitiCatalog.PickRandomScribble(rng, usedIds, includeCustom: incCustom, customOnly: customOnly);
                if (entry == null)
                    break;
                usedIds?.Add(entry.Id);

                Vector2 a = anchors[order[i]];
                float nz = Mathf.Clamp(a.x + (float)(rng.NextDouble() * 0.06 - 0.03), -0.45f, 0.45f);
                float ny = Mathf.Clamp(a.y + (float)(rng.NextDouble() * 0.08 - 0.04), 0.14f, 0.89f);
                float sc = 0.22f + (float)rng.NextDouble() * 0.14f;
                float rot = (float)(rng.NextDouble() * 20.0 - 10.0);
                float op = Mathf.Clamp(RollOpacity(rng, weatherPreset) * 0.96f, 0.45f, 0.98f);

                list.Add(new ScribbleSpec
                {
                    Id = entry.Id,
                    NormZ = nz,
                    NormY = ny,
                    Scale = sc,
                    RotDeg = rot,
                    Opacity = op,
                });
            }
            return list.ToArray();
        }

        private static float RollOpacity(System.Random rng, int weatherPreset)
        {
            float minOp, maxOp;
            switch (weatherPreset)
            {
                case 0: minOp = 0.90f; maxOp = 1.00f; break;
                case 2: minOp = 0.50f; maxOp = 0.80f; break;
                default: minOp = 0.72f; maxOp = 0.98f; break;
            }
            return minOp + (float)rng.NextDouble() * (maxOp - minOp);
        }

        public static string SerializeScribbles(ScribbleSpec[] scribbles)
        {
            if (scribbles == null || scribbles.Length == 0)
                return "";
            var sb = new StringBuilder();
            var inv = CultureInfo.InvariantCulture;
            for (int i = 0; i < scribbles.Length; i++)
            {
                if (string.IsNullOrEmpty(scribbles[i].Id))
                    continue;
                if (sb.Length > 0) sb.Append('|');
                sb.Append(scribbles[i].Id).Append(',')
                  .Append(scribbles[i].NormZ.ToString("0.###", inv)).Append(',')
                  .Append(scribbles[i].NormY.ToString("0.###", inv)).Append(',')
                  .Append(scribbles[i].Scale.ToString("0.###", inv)).Append(',')
                  .Append(scribbles[i].RotDeg.ToString("0.#", inv)).Append(',')
                  .Append(scribbles[i].Opacity.ToString("0.##", inv));
            }
            return sb.ToString();
        }

        public static ScribbleSpec[] ParseScribbles(string raw)
        {
            if (string.IsNullOrEmpty(raw))
                return Array.Empty<ScribbleSpec>();
            string[] items = raw.Split(new[] { '|' }, StringSplitOptions.RemoveEmptyEntries);
            var list = new List<ScribbleSpec>(items.Length);
            var inv = CultureInfo.InvariantCulture;
            foreach (string item in items)
            {
                string[] parts = item.Split(',');
                if (parts.Length < 6 || string.IsNullOrEmpty(parts[0]))
                    continue;
                if (float.TryParse(parts[1], NumberStyles.Float, inv, out float nz)
                    && float.TryParse(parts[2], NumberStyles.Float, inv, out float ny)
                    && float.TryParse(parts[3], NumberStyles.Float, inv, out float sc)
                    && float.TryParse(parts[4], NumberStyles.Float, inv, out float rot)
                    && float.TryParse(parts[5], NumberStyles.Float, inv, out float op))
                {
                    list.Add(new ScribbleSpec
                    {
                        Id = parts[0],
                        NormZ = Mathf.Clamp(nz, -0.46f, 0.46f),
                        NormY = Mathf.Clamp(ny, 0.12f, 0.90f),
                        Scale = Mathf.Clamp(sc, 0.16f, 0.45f),
                        RotDeg = Mathf.Clamp(rot, -18f, 18f),
                        Opacity = Mathf.Clamp(op, 0.30f, 1.0f),
                    });
                }
            }
            return list.ToArray();
        }

        public static int StableHash(string s)
        {
            unchecked
            {
                int h = 23;
                if (s != null)
                {
                    for (int i = 0; i < s.Length; i++)
                        h = h * 31 + s[i];
                }
                return h;
            }
        }
    }
}

using System;
using System.Collections.Generic;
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

    internal struct SideSpec
    {
        public string PrimaryId;
        public string AccentId;
        public PlacementZone Zone;
        public float Opacity;
        public float Reach; // 0 = Auto (standing ground-reach for E2E/burners, full for wholecars), else 0.40..1.00
        public int VariantSeed;

        public bool IsEmpty => string.IsNullOrEmpty(PrimaryId) && string.IsNullOrEmpty(AccentId);
    }

    // Per-car graffiti settings stored inside car.KeyValueObject under "graffiti",
    // so every car's tags persist across saves and sync across multiplayer.
    internal readonly struct CarGraffitiState
    {
        public const string Key = "graffiti";
        private readonly Car _car;
        private readonly KeyValueProperties _p;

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

        public void SetClean()
        {
            if (!AuthorizedToWrite)
                return;
            ModeOverride = "clean";
            RightPrimary = "";
            RightAccent = "";
            LeftPrimary = "";
            LeftAccent = "";
            GraffitiManager.RefreshCar(_car);
        }

        public void ResetToAuto()
        {
            if (!AuthorizedToWrite)
                return;
            ModeOverride = "";
            RightPrimary = "";
            RightAccent = "";
            LeftPrimary = "";
            LeftAccent = "";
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

            ModeOverride = "manual";
            if (rightSide)
            {
                SideSpec r = RollSide(rng, panel, cats, GraffitiSettings.AccentChance, GraffitiSettings.WeatheringPreset, null);
                RightPrimary = r.PrimaryId;
                RightAccent = r.AccentId;
                RightZone = r.Zone;
                RightOpacity = r.Opacity;
                RightReach = r.Reach;
            }
            if (leftSide)
            {
                SideSpec l = RollSide(rng, panel, cats, GraffitiSettings.AccentChance, GraffitiSettings.WeatheringPreset, RightPrimary);
                LeftPrimary = l.PrimaryId;
                LeftAccent = l.AccentId;
                LeftZone = l.Zone;
                LeftOpacity = l.Opacity;
                LeftReach = l.Reach;
            }
            GraffitiManager.RefreshCar(_car);
        }

        public void MirrorRightToLeft()
        {
            if (!AuthorizedToWrite)
                return;
            Resolve(out SideSpec r, out _);
            ModeOverride = r.IsEmpty ? "clean" : "manual";
            RightPrimary = r.PrimaryId;
            RightAccent = r.AccentId;
            RightZone = r.Zone;
            RightOpacity = r.Opacity;
            RightReach = r.Reach;
            LeftPrimary = r.PrimaryId;
            LeftAccent = r.AccentId;
            LeftZone = r.Zone;
            LeftOpacity = r.Opacity;
            LeftReach = r.Reach;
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
                };
                left = new SideSpec
                {
                    PrimaryId = LeftPrimary,
                    AccentId = LeftAccent,
                    Zone = LeftZone,
                    Opacity = LeftOpacity,
                    Reach = LeftReach,
                    VariantSeed = baseSeed ^ 0x2468,
                };
                return;
            }

            // Inherit world Auto/Manual mode
            if (!GraffitiSettings.AutoEnabled || !GraffitiSettings.IsAutoEligible(_car))
                return;

            int carSeed = StableHash((_car.id ?? _car.DisplayName ?? "car") + "#" + GraffitiSettings.WorldSeed);
            var rng = new System.Random(carSeed);
            float roll = (float)rng.NextDouble();
            if (roll > GraffitiSettings.AutoCoverage)
                return;

            CarPanelDef panel = GraffitiCatalog.PanelFor(_car);
            HashSet<string> cats = GraffitiSettings.EnabledCategories;
            float accentChance = GraffitiSettings.AccentChance;
            int weather = GraffitiSettings.WeatheringPreset;

            // Realistic freight distribution: ~70% get both sides tagged, ~30% get only one side!
            int sideMode = rng.Next(100);
            if (sideMode < 70 || sideMode < 85)
                right = RollSide(rng, panel, cats, accentChance, weather, null);
            if (sideMode < 70 || sideMode >= 85)
                left = RollSide(rng, panel, cats, accentChance, weather, right.PrimaryId);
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
            string p = ShortName(s.PrimaryId);
            string a = ShortName(s.AccentId);
            if (!string.IsNullOrEmpty(p) && !string.IsNullOrEmpty(a))
                return p + " + " + a;
            return !string.IsNullOrEmpty(p) ? p : a;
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
            GraffitiEntry primary = GraffitiCatalog.PickRandom(rng, panel, accentSlot: false, cats, excludeId: excludePrimary);
            GraffitiEntry accent = null;
            bool isFullStrip = primary != null && (primary.Role == "wholecar" || primary.Role == "end2end");
            // Even full ground-reach strips occasionally get an extra hobo chalk moniker or tag up near an upper corner!
            float effAccentChance = isFullStrip ? accentChance * 0.45f : accentChance;
            if (primary != null && primary.Role != "wholecar" && rng.NextDouble() < effAccentChance)
                accent = GraffitiCatalog.PickRandom(rng, panel, accentSlot: true, cats, excludeId: primary.Id);

            PlacementZone zone = PlacementZone.Auto;
            if (isFullStrip)
            {
                zone = PlacementZone.Full;
            }
            else if (panel != null && panel.DoorHalf > 0.2f && rng.NextDouble() < 0.25)
            {
                zone = rng.Next(2) == 0 ? PlacementZone.LeftPanel : PlacementZone.RightPanel;
            }
            else
            {
                zone = PlacementZone.Full;
            }

            float minOp, maxOp;
            switch (weatherPreset)
            {
                case 0: minOp = 0.90f; maxOp = 1.00f; break;
                case 2: minOp = 0.50f; maxOp = 0.80f; break;
                default: minOp = 0.72f; maxOp = 0.98f; break;
            }
            float opacity = minOp + (float)rng.NextDouble() * (maxOp - minOp);

            return new SideSpec
            {
                PrimaryId = primary?.Id ?? "",
                AccentId = accent?.Id ?? "",
                Zone = zone,
                Opacity = opacity,
                Reach = 0f, // Auto ground-reach!
                VariantSeed = rng.Next(),
            };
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

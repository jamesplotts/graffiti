using System;
using System.Collections.Generic;
using Game.State;
using Helpers;
using KeyValue.Runtime;
using Model;

namespace Graffiti
{
    // World-level Graffiti settings stored in the save's GameKeyValueObject so Auto/Manual
    // preference, main graffiti percentage, small scribble percentage, max scribbles per side,
    // allowed car types, and allowed styles persist with the save and stay in sync in multiplayer.
    internal static class GraffitiSettings
    {
        private const string SaveKey = "graffiti.settings";

        // Fallback values when no save is open yet.
        private static bool _fallbackAuto;
        private static float _fallbackCoverage = 0.45f;
        private static float _fallbackScribbleCoverage = 0.65f;
        private static int _fallbackMaxScribbles = 3;
        private static float _fallbackAccentChance = 0.50f;
        private static int _fallbackWeathering = 1; // 0 = Fresh, 1 = Realistic Mix, 2 = Weathered
        private static int _fallbackWorldSeed = 1;
        private static bool _fallbackFreight = true;
        private static bool _fallbackMow = true;
        private static bool _fallbackCaboose;
        private static bool _fallbackPassenger;
        private static bool _fallbackLoco;
        private static bool _fallbackIncludeCustom = true;
        private static bool _fallbackCustomOnly;
        private static HashSet<string> _fallbackCats = new HashSet<string>(GraffitiCatalog.CategoryOrder, StringComparer.OrdinalIgnoreCase);

        private static IKeyValueObject GameKvo
        {
            get
            {
                try { return StateManager.Shared?.Storage?.GameKeyValueObject; }
                catch (Exception) { return null; }
            }
        }

        private static bool TryProps(out KeyValueProperties props)
        {
            IKeyValueObject kvo = GameKvo;
            if (kvo == null)
            {
                props = default;
                return false;
            }
            props = new KeyValueProperties(kvo, SaveKey);
            return true;
        }

        public static bool CanWrite => !TryProps(out var p) || p.AuthorizedToWrite;

        public static bool AutoEnabled
        {
            get => TryProps(out var p) ? p["auto"].BoolValueOrDefault(false) : _fallbackAuto;
            set
            {
                _fallbackAuto = value;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["auto"] = Value.Bool(value);
                GraffitiManager.RefreshAllCars();
            }
        }

        // Percentage (0.0 .. 1.0) of eligible cars that receive main graffiti pieces.
        public static float AutoCoverage
        {
            get => TryProps(out var p) ? Clamp01(p["coverage"].FloatValueOrDefault(0.45f)) : _fallbackCoverage;
            set
            {
                float v = Clamp01(value);
                _fallbackCoverage = v;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["coverage"] = Value.Float(v);
                GraffitiManager.RefreshAllCars();
            }
        }

        // Percentage (0.0 .. 1.0) of eligible cars that receive random small yard scribbles / crew tags / symbols.
        public static float ScribbleCoverage
        {
            get => TryProps(out var p) ? Clamp01(p["scCov"].FloatValueOrDefault(0.65f)) : _fallbackScribbleCoverage;
            set
            {
                float v = Clamp01(value);
                _fallbackScribbleCoverage = v;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["scCov"] = Value.Float(v);
                GraffitiManager.RefreshAllCars();
            }
        }

        // Maximum random small scribbles scattered on each side of a car (0 .. 5).
        public static int MaxScribblesPerSide
        {
            get => TryProps(out var p) ? ClampInt(p["scMax"].IntValueOrDefault(3), 0, GraffitiOverlayBehaviour.MaxScribbles) : _fallbackMaxScribbles;
            set
            {
                int v = ClampInt(value, 0, GraffitiOverlayBehaviour.MaxScribbles);
                _fallbackMaxScribbles = v;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["scMax"] = Value.Int(v);
                GraffitiManager.RefreshAllCars();
            }
        }

        public static float AccentChance
        {
            get => TryProps(out var p) ? Clamp01(p["accent"].FloatValueOrDefault(0.50f)) : _fallbackAccentChance;
            set
            {
                float v = Clamp01(value);
                _fallbackAccentChance = v;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["accent"] = Value.Float(v);
                GraffitiManager.RefreshAllCars();
            }
        }

        // 0 = Fresh (0.90..1.0), 1 = Realistic Mix (0.72..0.98), 2 = Weathered (0.50..0.80)
        public static int WeatheringPreset
        {
            get => TryProps(out var p) ? p["weather"].IntValueOrDefault(1) : _fallbackWeathering;
            set
            {
                _fallbackWeathering = value;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["weather"] = Value.Int(value);
                GraffitiManager.RefreshAllCars();
            }
        }

        public static int WorldSeed
        {
            get => TryProps(out var p) ? p["seed"].IntValueOrDefault(1) : _fallbackWorldSeed;
            set
            {
                _fallbackWorldSeed = value;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["seed"] = Value.Int(value);
                GraffitiManager.RefreshAllCars();
            }
        }

        public static bool TagFreight
        {
            get => TryProps(out var p) ? p["tFreight"].BoolValueOrDefault(true) : _fallbackFreight;
            set { _fallbackFreight = value; SetBool("tFreight", value); }
        }

        public static bool TagMow
        {
            get => TryProps(out var p) ? p["tMow"].BoolValueOrDefault(true) : _fallbackMow;
            set { _fallbackMow = value; SetBool("tMow", value); }
        }

        public static bool TagCaboose
        {
            get => TryProps(out var p) ? p["tCaboose"].BoolValueOrDefault(false) : _fallbackCaboose;
            set { _fallbackCaboose = value; SetBool("tCaboose", value); }
        }

        public static bool TagPassenger
        {
            get => TryProps(out var p) ? p["tPass"].BoolValueOrDefault(false) : _fallbackPassenger;
            set { _fallbackPassenger = value; SetBool("tPass", value); }
        }

        public static bool TagLocomotives
        {
            get => TryProps(out var p) ? p["tLoco"].BoolValueOrDefault(false) : _fallbackLoco;
            set { _fallbackLoco = value; SetBool("tLoco", value); }
        }

        // Include PNGs dropped in Documents/Railroader/GraffitiCustom (or Mods/Graffiti/Custom) in Auto-Tag & Randomize.
        public static bool AutoIncludeCustom
        {
            get => TryProps(out var p) ? p["incCustom"].BoolValueOrDefault(true) : _fallbackIncludeCustom;
            set { _fallbackIncludeCustom = value; SetBool("incCustom", value); }
        }

        // When true (and custom overlays exist), Auto-Tag & Randomize pick exclusively from Custom overlays.
        public static bool AutoCustomOnly
        {
            get => TryProps(out var p) ? p["onlyCustom"].BoolValueOrDefault(false) : _fallbackCustomOnly;
            set { _fallbackCustomOnly = value; SetBool("onlyCustom", value); }
        }

        public static HashSet<string> EnabledCategories
        {
            get
            {
                if (TryProps(out var p))
                {
                    Value v = p["cats"];
                    if (v.Type == KeyValue.Runtime.ValueType.String && !string.IsNullOrEmpty(v.StringValue))
                    {
                        return new HashSet<string>(
                            v.StringValue.Split(new[] { '|' }, StringSplitOptions.RemoveEmptyEntries),
                            StringComparer.OrdinalIgnoreCase);
                    }
                    return new HashSet<string>(GraffitiCatalog.CategoryOrder, StringComparer.OrdinalIgnoreCase);
                }
                return new HashSet<string>(_fallbackCats, StringComparer.OrdinalIgnoreCase);
            }
            set
            {
                var set = value != null && value.Count > 0
                    ? new HashSet<string>(value, StringComparer.OrdinalIgnoreCase)
                    : new HashSet<string>(GraffitiCatalog.CategoryOrder, StringComparer.OrdinalIgnoreCase);
                _fallbackCats = set;
                if (TryProps(out var p) && p.AuthorizedToWrite)
                    p["cats"] = Value.String(string.Join("|", set));
                GraffitiManager.RefreshAllCars();
            }
        }

        public static bool IsCategoryEnabled(string cat) => EnabledCategories.Contains(cat);

        public static void SetCategoryEnabled(string cat, bool on)
        {
            HashSet<string> cats = EnabledCategories;
            if (on)
                cats.Add(cat);
            else if (cats.Count > 1)
                cats.Remove(cat);
            EnabledCategories = cats;
        }

        public static bool IsAutoEligible(Car car)
        {
            if (car == null)
                return false;
            CarType ct = car.CarType;
            if (ct.IsLocomotive || ct.IsTender)
                return TagLocomotives;
            if (ct.IsCaboose)
                return TagCaboose;
            if (ct.IsCoach || ct.IsBaggage)
                return TagPassenger;
            if (ct.IsMaintenanceOfWay)
                return TagMow;
            return TagFreight;
        }

        private static void SetBool(string key, bool value)
        {
            if (TryProps(out var p) && p.AuthorizedToWrite)
                p[key] = Value.Bool(value);
            GraffitiManager.RefreshAllCars();
        }

        private static float Clamp01(float v) => v < 0f ? 0f : v > 1f ? 1f : v;
        private static int ClampInt(int v, int min, int max) => v < min ? min : v > max ? max : v;
    }
}

using System;
using System.Collections.Generic;
using System.Linq;
using Model;
using UI.Builder;
using UI.Windows;
using UnityEngine;

namespace Graffiti
{
    // Resizable graffiti picker & world Auto/Manual settings window.
    // Opened from the car's Customize window or Car Inspector tab.
    internal sealed class GraffitiWindow : BuilderWindowBase
    {
        private static GraffitiWindow _shared;
        private static Car _car;
        private static int _activeTab; // 0 = This Car, 1 = Auto & World Settings
        private static string _rightCat = "End-to-Ends";
        private static string _leftCat = "End-to-Ends";
        private static string _rightSearch = "";
        private static string _leftSearch = "";

        private static readonly string[] ZoneLabels = { "Auto", "Full Side", "Center", "Left Panel", "Right Panel" };
        private static readonly string[] WeatherLabels = { "Fresh Paint", "Realistic Mix", "Weathered / Faded" };

        private const int MaxDropdownRows = 255;

        public override string Identifier => "jamesplotts.graffiti";

        protected override string Title => _car != null ? "Graffiti: " + _car.DisplayName : "Graffiti";

        public override WindowConfig Config =>
            WindowConfig.Resizable(new Vector2Int(510, 700), new Vector2Int(390, 440), Window.Position.UpperRight);

        public static void Show(Car car, int tab = 0)
        {
            if (_shared == null)
            {
                WindowManager manager = WindowManager.Shared;
                if (manager == null)
                    return;
                _shared = manager.CreateWindowWithComponent<GraffitiWindow>();
            }
            _car = car;
            _activeTab = tab;
            _shared.Show();
            _shared.RebuildPanel();
        }

        public static void CloseIfOpen()
        {
            if (_shared != null && _shared.Window.IsShown)
                _shared.Window.CloseWindow();
        }

        public static void RefreshIfShowing(Car car)
        {
            if (_shared != null && _shared.Window.IsShown && (_car == car || car == null))
                _shared.RebuildPanel();
        }

        protected override void BuildContent(UIPanelBuilder builder)
        {
            builder.HStack(tabs =>
            {
                tabs.AddButtonSelectable("This Car", _activeTab == 0, () => { _activeTab = 0; builder.Rebuild(); });
                tabs.AddButtonSelectable("Auto / Manual Settings", _activeTab == 1, () => { _activeTab = 1; builder.Rebuild(); });
            });
            builder.Spacer(6f);

            builder.VScrollView(scroll =>
            {
                if (_activeTab == 0)
                    BuildCarTab(scroll, builder);
                else
                    BuildSettingsTab(scroll, builder);
            });
        }

        private static void BuildCarTab(UIPanelBuilder scroll, UIPanelBuilder root)
        {
            Car car = _car;
            if (car == null)
            {
                scroll.AddLabelEmptyState("Select any car and click Graffiti from its Car tab or Customize window.");
                return;
            }

            var state = new CarGraffitiState(car);
            bool canWrite = state.AuthorizedToWrite;

            string libNote = GraffitiCatalog.CustomTotalCount > 0
                ? $"Library: <b>{GraffitiCatalog.All.Count:N0}</b> overlays (<b>{GraffitiCatalog.CustomTotalCount}</b> custom)."
                : $"Library: <b>{GraffitiCatalog.All.Count:N0}</b> overlays.";
            scroll.AddField("Status", state.Summary());
            scroll.AddLabel($"<size=85%>Overlays sit on top of the car's existing livery without changing its paint scheme or colors. {libNote}</size>");
            scroll.Spacer(4f);

            // Resolve what's currently displayed on each side so editing from Auto starts with what you see!
            state.Resolve(out SideSpec rightSpec, out SideSpec leftSpec);

            // Quick car actions
            scroll.ButtonStrip(strip =>
            {
                strip.AddButtonCompact("Randomize Both", () =>
                {
                    new CarGraffitiState(car).Randomize(rightSide: true, leftSide: true);
                    root.Rebuild();
                });
                strip.AddButtonCompact("Clean Car", () =>
                {
                    new CarGraffitiState(car).SetClean();
                    root.Rebuild();
                });
                if (!string.IsNullOrEmpty(state.ModeOverride))
                {
                    strip.AddButtonCompact("Follow Auto/Manual", () =>
                    {
                        new CarGraffitiState(car).ResetToAuto();
                        root.Rebuild();
                    });
                }
            });

            // Yard Scribbles quick controls (for scattered corner tags & street symbols!)
            scroll.ButtonStrip(strip =>
            {
                strip.AddButtonCompact($"Re-Roll Scribbles (R:{rightSpec.ScribbleCount} / L:{leftSpec.ScribbleCount})", () =>
                {
                    if (!canWrite) return;
                    new CarGraffitiState(car).RerollScribbles();
                    root.Rebuild();
                });
                strip.AddButtonCompact("Clear Scribbles", () =>
                {
                    if (!canWrite) return;
                    new CarGraffitiState(car).ClearScribbles();
                    root.Rebuild();
                });
            });

            // Coupled consist actions
            scroll.ButtonStrip(strip =>
            {
                strip.AddButtonCompact("Tag Coupled Consist", () =>
                {
                    foreach (Car c in car.EnumerateCoupled())
                    {
                        if (c != null)
                            new CarGraffitiState(c).Randomize(rightSide: true, leftSide: true);
                    }
                    root.Rebuild();
                });
                strip.AddButtonCompact("Clean Coupled Consist", () =>
                {
                    foreach (Car c in car.EnumerateCoupled())
                    {
                        if (c != null)
                            new CarGraffitiState(c).SetClean();
                    }
                    root.Rebuild();
                });
            });

            scroll.Spacer(4f);

            scroll.AddSection("Right Side (+X)", sec =>
                BuildSideSection(sec, root, car, isRight: true, rightSpec, leftSpec, ref _rightCat, ref _rightSearch, canWrite));

            scroll.AddSection("Left Side (-X)", sec =>
                BuildSideSection(sec, root, car, isRight: false, leftSpec, rightSpec, ref _leftCat, ref _leftSearch, canWrite));
        }

        private static void BuildSideSection(
            UIPanelBuilder sec,
            UIPanelBuilder root,
            Car car,
            bool isRight,
            SideSpec current,
            SideSpec other,
            ref string categoryFilter,
            ref string searchQuery,
            bool canWrite)
        {
            string localCat = categoryFilter;
            string localSearch = searchQuery ?? "";

            var catOptions = new List<string>();
            catOptions.AddRange(GraffitiCatalog.PickerCategoryOrder);
            catOptions.Add("All");
            int catIdx = Math.Max(0, catOptions.FindIndex(c => string.Equals(c, localCat, StringComparison.OrdinalIgnoreCase)));

            sec.AddField("Filter Style", sec.AddDropdown(catOptions, catIdx, idx =>
            {
                string chosen = catOptions[Mathf.Clamp(idx, 0, catOptions.Count - 1)];
                if (isRight) _rightCat = chosen;
                else _leftCat = chosen;
                root.Rebuild();
            }));

            if (string.Equals(localCat, GraffitiCatalog.CustomCategory, StringComparison.OrdinalIgnoreCase))
            {
                sec.AddLabel(GraffitiCatalog.CustomTotalCount > 0
                    ? $"<size=82%>Loaded <b>{GraffitiCatalog.CustomTotalCount}</b> custom overlays from <i>GraffitiCustom</i>.</size>"
                    : "<size=82%>Drop transparent PNGs into <b>Documents\\Railroader\\GraffitiCustom</b>, then click <b>Reload Custom</b>.</size>");
                sec.ButtonStrip(cs =>
                {
                    cs.AddButtonCompact("Reload Custom", () =>
                    {
                        GraffitiCatalog.ReloadCustom();
                        root.Rebuild();
                    });
                    cs.AddButtonCompact("Open Custom Folder", OpenCustomFolder);
                });
            }

            // Fast text search across all 1,000 overlays (e.g. "Ozzy", "Chimp", "Catrina", "Skull", "BAMC")
            sec.AddField("Search Name", sec.AddInputField(localSearch, q =>
            {
                string clean = q ?? "";
                if (isRight) _rightSearch = clean;
                else _leftSearch = clean;
                root.Rebuild();
            }, "Search e.g. Ozzy, Chimp, Skull...", 32));

            // When user types a search query, search across ALL 1,000 overlays unless they explicitly want narrow results;
            // if category has matches show those, else fallback to global search!
            List<GraffitiEntry> filtered = GraffitiCatalog.ForCategory(localCat, localSearch);
            if (!string.IsNullOrWhiteSpace(localSearch) && filtered.Count == 0 && localCat != "All")
                filtered = GraffitiCatalog.ForCategory("All", localSearch);

            var primaryIds = new List<string> { "" };
            var primaryLabels = new List<string> { "(None)" };
            int limit = Math.Min(filtered.Count, MaxDropdownRows);
            for (int i = 0; i < limit; i++)
            {
                GraffitiEntry e = filtered[i];
                primaryIds.Add(e.Id);
                primaryLabels.Add(localCat == "All" || !string.IsNullOrWhiteSpace(localSearch)
                    ? $"[{e.Category}] {e.Name}"
                    : e.Name);
            }
            if (!string.IsNullOrEmpty(current.PrimaryId) && !primaryIds.Contains(current.PrimaryId))
            {
                GraffitiEntry curEntry = GraffitiCatalog.Find(current.PrimaryId);
                primaryIds.Insert(1, current.PrimaryId);
                primaryLabels.Insert(1, curEntry != null ? $"[{curEntry.Category}] {curEntry.Name}" : current.PrimaryId);
            }
            int pIdx = Math.Max(0, primaryIds.IndexOf(current.PrimaryId ?? ""));

            string pieceLabel = filtered.Count > limit
                ? $"Main Piece ({limit}/{filtered.Count})"
                : $"Main Piece ({filtered.Count})";

            sec.AddField(pieceLabel, sec.AddDropdown(primaryLabels, pIdx, idx =>
            {
                if (!canWrite) return;
                string id = primaryIds[Mathf.Clamp(idx, 0, primaryIds.Count - 1)];
                ApplyManualSide(car, isRight, current, other, primaryId: id);
                root.Rebuild();
            }));

            // Fast < / > cycling & single-side randomizer
            sec.ButtonStrip(strip =>
            {
                strip.AddButtonCompact("< Prev", () =>
                {
                    if (!canWrite || primaryIds.Count <= 1) return;
                    int next = pIdx <= 1 ? primaryIds.Count - 1 : pIdx - 1;
                    ApplyManualSide(car, isRight, current, other, primaryId: primaryIds[next]);
                    root.Rebuild();
                });
                strip.AddButtonCompact("Next >", () =>
                {
                    if (!canWrite || primaryIds.Count <= 1) return;
                    int next = pIdx + 1 >= primaryIds.Count ? 1 : pIdx + 1;
                    ApplyManualSide(car, isRight, current, other, primaryId: primaryIds[next]);
                    root.Rebuild();
                });
                strip.AddButtonCompact("Random Side", () =>
                {
                    if (!canWrite) return;
                    var st = new CarGraffitiState(car);
                    EnsureManualPreserving(st, isRight ? current : other, isRight ? other : current);
                    st.Randomize(rightSide: isRight, leftSide: !isRight);
                    root.Rebuild();
                });
                if (isRight)
                {
                    strip.AddButtonCompact("Copy to Left", () =>
                    {
                        if (!canWrite) return;
                        new CarGraffitiState(car).MirrorRightToLeft();
                        root.Rebuild();
                    });
                }
            });

            // Secondary Accent / Hobo Moniker / Tag / Stencil slot (kept snappy <= 200 items)
            var accentIds = new List<string> { "" };
            var accentLabels = new List<string> { "(None)" };
            var accentOrdered = GraffitiCatalog.All
                .Where(e => e.Role == "accent" || e.Role == "both")
                .OrderBy(e => e.Role == "accent" ? 0 : 1)
                .ThenBy(e => e.Category)
                .ThenBy(e => e.Name)
                .Take(200);
            foreach (GraffitiEntry e in accentOrdered)
            {
                accentIds.Add(e.Id);
                accentLabels.Add($"[{e.Category}] {e.Name}");
            }
            if (!string.IsNullOrEmpty(current.AccentId) && !accentIds.Contains(current.AccentId))
            {
                GraffitiEntry curAcc = GraffitiCatalog.Find(current.AccentId);
                accentIds.Insert(1, current.AccentId);
                accentLabels.Insert(1, curAcc != null ? $"[{curAcc.Category}] {curAcc.Name}" : current.AccentId);
            }
            int aIdx = Math.Max(0, accentIds.IndexOf(current.AccentId ?? ""));

            sec.AddField("Accent / Moniker", sec.AddDropdown(accentLabels, aIdx, idx =>
            {
                if (!canWrite) return;
                string id = accentIds[Mathf.Clamp(idx, 0, accentIds.Count - 1)];
                ApplyManualSide(car, isRight, current, other, accentId: id);
                root.Rebuild();
            }));

            // Placement Zone
            sec.AddField("Placement", sec.AddDropdown(ZoneLabels.ToList(), (int)current.Zone, idx =>
            {
                if (!canWrite) return;
                ApplyManualSide(car, isRight, current, other, zone: (PlacementZone)Mathf.Clamp(idx, 0, ZoneLabels.Length - 1));
                root.Rebuild();
            }));

            // Vertical Reach / Height slider
            float curReach = current.Reach;
            sec.AddField("Reach / Height", sec.AddSlider(
                () => curReach <= 0.1f ? 0.62f : curReach,
                () => curReach <= 0.1f ? "Auto (Ground Reach)" : $"{Mathf.RoundToInt(curReach * 100f)}%",
                val =>
                {
                    if (!canWrite) return;
                    curReach = val;
                    ApplyManualSide(car, isRight, current, other, reach: val);
                },
                0.38f, 1.0f, wholeNumbers: false));

            // Freshness / Opacity Slider
            float curOpacity = current.Opacity > 0.05f ? current.Opacity : 0.94f;
            sec.AddField("Freshness", sec.AddSlider(
                () => curOpacity,
                () => $"{Mathf.RoundToInt(curOpacity * 100f)}%",
                val =>
                {
                    if (!canWrite) return;
                    curOpacity = val;
                    ApplyManualSide(car, isRight, current, other, opacity: val);
                },
                0.30f, 1.0f, wholeNumbers: false));
        }

        private static void EnsureManualPreserving(CarGraffitiState st, SideSpec right, SideSpec left)
        {
            if (st.ModeOverride != "manual")
            {
                st.ModeOverride = "manual";
                st.RightPrimary = right.PrimaryId ?? "";
                st.RightAccent = right.AccentId ?? "";
                st.RightZone = right.Zone;
                st.RightOpacity = right.Opacity > 0.05f ? right.Opacity : 0.94f;
                st.RightReach = right.Reach;
                st.RightScribblesRaw = CarGraffitiState.SerializeScribbles(right.Scribbles);
                st.LeftPrimary = left.PrimaryId ?? "";
                st.LeftAccent = left.AccentId ?? "";
                st.LeftZone = left.Zone;
                st.LeftOpacity = left.Opacity > 0.05f ? left.Opacity : 0.94f;
                st.LeftReach = left.Reach;
                st.LeftScribblesRaw = CarGraffitiState.SerializeScribbles(left.Scribbles);
            }
        }

        private static void ApplyManualSide(
            Car car,
            bool isRight,
            SideSpec current,
            SideSpec other,
            string primaryId = null,
            string accentId = null,
            PlacementZone? zone = null,
            float? opacity = null,
            float? reach = null)
        {
            var st = new CarGraffitiState(car);
            EnsureManualPreserving(st, isRight ? current : other, isRight ? other : current);

            if (isRight)
            {
                if (primaryId != null) st.RightPrimary = primaryId;
                if (accentId != null) st.RightAccent = accentId;
                if (zone.HasValue) st.RightZone = zone.Value;
                if (opacity.HasValue) st.RightOpacity = opacity.Value;
                if (reach.HasValue) st.RightReach = reach.Value;
            }
            else
            {
                if (primaryId != null) st.LeftPrimary = primaryId;
                if (accentId != null) st.LeftAccent = accentId;
                if (zone.HasValue) st.LeftZone = zone.Value;
                if (opacity.HasValue) st.LeftOpacity = opacity.Value;
                if (reach.HasValue) st.LeftReach = reach.Value;
            }
            GraffitiManager.RefreshCar(car);
        }

        private static void BuildSettingsTab(UIPanelBuilder scroll, UIPanelBuilder root)
        {
            bool canWrite = GraffitiSettings.CanWrite;

            scroll.AddSection("Application Mode & Coverage %", sec =>
            {
                sec.AddLabel("<size=85%>Choose whether cars stay clean until painted manually, or automatically receive railcar graffiti and scattered small yard scribbles. Dial the percentage sliders below to control how heavily marked your railroad is.</size>");
                sec.HStack(row =>
                {
                    row.AddButtonSelectable("Manual Only", !GraffitiSettings.AutoEnabled, () =>
                    {
                        if (!canWrite) return;
                        GraffitiSettings.AutoEnabled = false;
                        root.Rebuild();
                    });
                    row.AddButtonSelectable("Auto-Tag Cars", GraffitiSettings.AutoEnabled, () =>
                    {
                        if (!canWrite) return;
                        GraffitiSettings.AutoEnabled = true;
                        root.Rebuild();
                    });
                });

                if (GraffitiSettings.AutoEnabled)
                {
                    sec.Spacer(4f);
                    sec.AddField("Cars With Main Graffiti", sec.AddSlider(
                        () => GraffitiSettings.AutoCoverage,
                        () => $"{Mathf.RoundToInt(GraffitiSettings.AutoCoverage * 100f)}%",
                        v => { if (canWrite) GraffitiSettings.AutoCoverage = v; },
                        0.0f, 1.0f, wholeNumbers: false));

                    sec.AddField("Cars With Yard Scribbles", sec.AddSlider(
                        () => GraffitiSettings.ScribbleCoverage,
                        () => $"{Mathf.RoundToInt(GraffitiSettings.ScribbleCoverage * 100f)}%",
                        v => { if (canWrite) GraffitiSettings.ScribbleCoverage = v; },
                        0.0f, 1.0f, wholeNumbers: false));

                    sec.AddField("Max Scribbles Per Side", sec.AddSlider(
                        () => GraffitiSettings.MaxScribblesPerSide,
                        () => GraffitiSettings.MaxScribblesPerSide == 0 ? "Off (0)" : $"{GraffitiSettings.MaxScribblesPerSide}",
                        v => { if (canWrite) GraffitiSettings.MaxScribblesPerSide = Mathf.RoundToInt(v); },
                        0f, GraffitiOverlayBehaviour.MaxScribbles, wholeNumbers: true));

                    sec.AddField("Secondary Moniker / Tag", sec.AddSlider(
                        () => GraffitiSettings.AccentChance,
                        () => $"{Mathf.RoundToInt(GraffitiSettings.AccentChance * 100f)}%",
                        v => { if (canWrite) GraffitiSettings.AccentChance = v; },
                        0.0f, 1.0f, wholeNumbers: false));

                    sec.AddField("Paint Freshness", sec.AddDropdown(WeatherLabels.ToList(), Mathf.Clamp(GraffitiSettings.WeatheringPreset, 0, 2), idx =>
                    {
                        if (!canWrite) return;
                        GraffitiSettings.WeatheringPreset = idx;
                        root.Rebuild();
                    }));
                }
            });

            scroll.AddSection("Auto-Tag Car Types", sec =>
            {
                sec.AddFieldToggle("Freight (Box, Gon, Hopper, Tank, Flat)", () => GraffitiSettings.TagFreight, v => { GraffitiSettings.TagFreight = v; }, canWrite);
                sec.AddFieldToggle("Maintenance of Way (MOW)", () => GraffitiSettings.TagMow, v => { GraffitiSettings.TagMow = v; }, canWrite);
                sec.AddFieldToggle("Cabooses", () => GraffitiSettings.TagCaboose, v => { GraffitiSettings.TagCaboose = v; }, canWrite);
                sec.AddFieldToggle("Passenger & Baggage Cars", () => GraffitiSettings.TagPassenger, v => { GraffitiSettings.TagPassenger = v; }, canWrite);
                sec.AddFieldToggle("Locomotives & Tenders", () => GraffitiSettings.TagLocomotives, v => { GraffitiSettings.TagLocomotives = v; }, canWrite);
            });

            scroll.AddSection("Custom Overlays (Drop-In Folder)", sec =>
            {
                string customStatus = GraffitiCatalog.CustomTotalCount > 0
                    ? $"Loaded <b>{GraffitiCatalog.CustomTotalCount}</b> custom overlays ({GraffitiCatalog.CustomMainCount} main + {GraffitiCatalog.CustomScribbleCount} scribbles)."
                    : "No custom images loaded yet. Drop transparent PNGs into <b>Documents\\Railroader\\GraffitiCustom</b> (subfolders: End-to-Ends, Wholecars, Burners, Monikers, Scribbles) and click Reload Custom — no restart or JSON needed.";
                sec.AddLabel($"<size=85%>{customStatus}</size>");
                sec.ButtonStrip(strip =>
                {
                    strip.AddButtonCompact("Reload Custom", () =>
                    {
                        GraffitiCatalog.ReloadCustom();
                        root.Rebuild();
                    });
                    strip.AddButtonCompact("Open Custom Folder", OpenCustomFolder);
                });
                sec.AddFieldToggle("Include Custom Overlays in Auto & Randomize", () => GraffitiSettings.AutoIncludeCustom, v =>
                {
                    GraffitiSettings.AutoIncludeCustom = v;
                    if (!v && GraffitiSettings.AutoCustomOnly)
                        GraffitiSettings.AutoCustomOnly = false;
                    root.Rebuild();
                }, canWrite);
                if (GraffitiCatalog.CustomTotalCount > 0)
                {
                    sec.AddFieldToggle("Custom Only (Skip Built-In Overlays)", () => GraffitiSettings.AutoCustomOnly, v =>
                    {
                        if (v && !GraffitiSettings.AutoIncludeCustom)
                            GraffitiSettings.AutoIncludeCustom = true;
                        GraffitiSettings.AutoCustomOnly = v;
                        root.Rebuild();
                    }, canWrite);
                }
            });

            scroll.AddSection("Allowed Main Styles (Auto & Randomize)", sec =>
            {
                sec.AddLabel($"<size=85%>Uncheck modern styles for a historic 1940s–60s hobo chalk & roller look, or leave all checked for the full <b>{GraffitiCatalog.All.Count:N0}-overlay</b> library (including <b>{GraffitiCatalog.Scribbles.Count}</b> small yard scribbles controlled by the slider above).</size>");
                foreach (string cat in GraffitiCatalog.CategoryOrder)
                {
                    string c = cat;
                    int count = GraffitiCatalog.ForCategory(c).Count;
                    sec.AddFieldToggle($"{c} ({count})", () => GraffitiSettings.IsCategoryEnabled(c), v =>
                    {
                        GraffitiSettings.SetCategoryEnabled(c, v);
                    }, canWrite);
                }
            });

            scroll.AddSection("Railroad Tools", sec =>
            {
                sec.AddLabel("<size=85%><b>Re-Roll Auto Graffiti</b> unlocks any clean-locked cars and rolls fresh auto graffiti & scribbles (keeping manually painted cars). <b>Clean All Cars</b> wipes every car and switches to Manual Only so Auto-Tag can be turned back on anytime.</size>");
                sec.ButtonStrip(strip =>
                {
                    strip.AddButtonCompact("Re-Roll Auto Graffiti", () =>
                    {
                        if (!canWrite) return;
                        TrainController tc = TrainController.Shared;
                        if (tc != null)
                        {
                            foreach (Car c in tc.Cars)
                            {
                                if (c == null) continue;
                                var st = new CarGraffitiState(c);
                                if (st.ModeOverride == "clean")
                                    st.ModeOverride = "";
                            }
                        }
                        if (!GraffitiSettings.AutoEnabled)
                            GraffitiSettings.AutoEnabled = true;
                        GraffitiSettings.WorldSeed = GraffitiSettings.WorldSeed + 1;
                        root.Rebuild();
                    });
                    strip.AddButtonCompact("Clean All Cars", () =>
                    {
                        if (!canWrite) return;
                        GraffitiSettings.AutoEnabled = false;
                        TrainController tc = TrainController.Shared;
                        if (tc != null)
                        {
                            foreach (Car c in tc.Cars)
                            {
                                if (c != null)
                                    new CarGraffitiState(c).ResetToAuto();
                            }
                        }
                        root.Rebuild();
                    });
                    strip.AddButtonCompact("Reset All to Auto", () =>
                    {
                        if (!canWrite) return;
                        TrainController tc = TrainController.Shared;
                        if (tc != null)
                        {
                            foreach (Car c in tc.Cars)
                            {
                                if (c != null)
                                    new CarGraffitiState(c).ResetToAuto();
                            }
                        }
                        GraffitiSettings.AutoEnabled = true;
                        GraffitiSettings.WorldSeed = GraffitiSettings.WorldSeed + 1;
                        root.Rebuild();
                    });
                });
            });

            scroll.AddLabel("<size=90%>Find other great mods at RailroaderMods.com</size>");
        }

        private static void OpenCustomFolder()
        {
            string dir = GraffitiCatalog.PrimaryCustomDirectory;
            if (string.IsNullOrEmpty(dir))
                return;
            try
            {
                if (!System.IO.Directory.Exists(dir))
                    System.IO.Directory.CreateDirectory(dir);
                Application.OpenURL("file://" + dir.Replace('\\', '/'));
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Warning("Graffiti: could not open custom folder " + dir + ": " + ex.Message);
            }
        }
    }
}

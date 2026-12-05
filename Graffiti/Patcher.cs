using System;
using HarmonyLib;
using Model;
using UI.Builder;
using UI.CarCustomizeWindow;
using UI.CarInspector;

namespace Graffiti
{
    internal static class Patcher
    {
        private static Harmony _harmony;

        public static void Patch(string id)
        {
            _harmony = new Harmony(id);
            try
            {
                _harmony.PatchAll(typeof(Patcher).Assembly);
                ModEntry.Log?.Info("Graffiti: patched Car.HandleModelsLoaded, CarCustomizeWindow, and CarInspector.");
            }
            catch (Exception ex)
            {
                _harmony.UnpatchAll(id);
                _harmony = null;
                ModEntry.Log?.Error("Graffiti: patching failed, mod inactive: " + ex.Message);
            }
        }

        public static void Unpatch()
        {
            _harmony?.UnpatchAll(_harmony.Id);
            _harmony = null;
        }
    }

    // Attach graffiti decal overlays to every car in the game once its 3D model loads.
    [HarmonyPatch(typeof(Car), "HandleModelsLoaded")]
    internal static class CarModelsLoadedPatch
    {
        private static void Postfix(Car __instance)
        {
            if (__instance == null || __instance.BodyTransform == null)
                return;
            try
            {
                GraffitiManager.EnsureAttached(__instance);
            }
            catch (Exception ex)
            {
                ModEntry.Log?.Error("Graffiti: failed attaching overlay to " + __instance.DisplayName + ": " + ex.Message);
            }
        }
    }

    // Adds a Graffiti section right inside the car's Customize window, alongside Paint Scheme,
    // without touching or replacing the car's livery.
    [HarmonyPatch(typeof(CarCustomizeWindow), "BuildToolsSection")]
    internal static class CustomizeWindowGraffitiPatch
    {
        private static void Postfix(CarCustomizeWindow __instance, UIPanelBuilder builder, Car ____car)
        {
            Car car = ____car;
            if (car == null)
                return;

            builder.AddSection("Graffiti Overlay", section =>
            {
                var state = new CarGraffitiState(car);
                section.AddField("Current", state.Summary());
                section.ButtonStrip(strip =>
                {
                    strip.AddButtonCompact("Edit Graffiti...", () => GraffitiWindow.Show(car, tab: 0));
                    strip.AddButtonCompact("Random", () =>
                    {
                        new CarGraffitiState(car).Randomize(rightSide: true, leftSide: true);
                        GraffitiWindow.RefreshIfShowing(car);
                        builder.Rebuild();
                    });
                    strip.AddButtonCompact("Clean", () =>
                    {
                        new CarGraffitiState(car).SetClean();
                        GraffitiWindow.RefreshIfShowing(car);
                        builder.Rebuild();
                    });
                    strip.AddButtonCompact("Auto / Manual", () => GraffitiWindow.Show(car, tab: 1));
                });
            });
        }
    }

    // Adds a compact Graffiti button to EVERY car's Car Inspector tab so players can also tag,
    // randomize, or clean foreign/interchange cars (not just player-owned cars).
    [HarmonyPatch(typeof(CarInspector), "PopulateCarPanel")]
    internal static class CarInspectorGraffitiPatch
    {
        private static void Postfix(UIPanelBuilder builder, Car ____car)
        {
            Car car = ____car;
            if (car == null)
                return;

            builder.Spacer(4f);
            builder.HStack(row =>
            {
                row.AddButtonCompact("Graffiti", () => GraffitiWindow.Show(car, tab: 0));
                row.AddButtonCompact("Random Tag", () =>
                {
                    new CarGraffitiState(car).Randomize(rightSide: true, leftSide: true);
                    GraffitiWindow.RefreshIfShowing(car);
                    builder.Rebuild();
                });
                row.Spacer();
            });
        }
    }
}

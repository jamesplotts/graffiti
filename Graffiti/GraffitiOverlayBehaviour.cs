using System;
using System.Collections.Generic;
using Effects.Decals;
using HarmonyLib;
using KeyValue.Runtime;
using Model;
using RollingStock;
using UnityEngine;
using UnityEngine.Rendering.Universal;
using Object = UnityEngine.Object;

namespace Graffiti
{
    // Coordinates attaching and refreshing GraffitiOverlayBehaviour across all loaded cars.
    internal static class GraffitiManager
    {
        public static void EnsureAttached(Car car)
        {
            if (car == null || car.BodyTransform == null)
                return;
            GraffitiOverlayBehaviour beh = car.GetComponent<GraffitiOverlayBehaviour>();
            if (beh == null)
                beh = car.gameObject.AddComponent<GraffitiOverlayBehaviour>();
            beh.Setup(car);
        }

        public static void RefreshCar(Car car)
        {
            if (car == null)
                return;
            GraffitiOverlayBehaviour beh = car.GetComponent<GraffitiOverlayBehaviour>();
            if (beh != null)
                beh.Refresh();
            else if (car.BodyTransform != null)
                EnsureAttached(car);
        }

        public static void RefreshAllCars()
        {
            TrainController tc = TrainController.Shared;
            if (tc == null)
                return;
            foreach (Car car in tc.Cars)
            {
                if (car != null && car.BodyTransform != null)
                    RefreshCar(car);
            }
        }

        public static void AttachToLoadedCars()
        {
            TrainController tc = TrainController.Shared;
            if (tc == null)
                return;
            int count = 0;
            foreach (Car car in tc.Cars)
            {
                if (car != null && car.BodyTransform != null)
                {
                    EnsureAttached(car);
                    count++;
                }
            }
            if (count > 0)
                ModEntry.Log?.Info($"Graffiti: attached to {count} loaded cars.");
        }

        public static void RemoveFromLoadedCars()
        {
            TrainController tc = TrainController.Shared;
            if (tc == null)
                return;
            foreach (Car car in tc.Cars)
            {
                if (car == null)
                    continue;
                GraffitiOverlayBehaviour beh = car.GetComponent<GraffitiOverlayBehaviour>();
                if (beh != null)
                    Object.Destroy(beh);
            }
        }
    }

    // Lives on each Car and manages up to 4 URP DecalProjectors (Right Primary, Right Accent,
    // Left Primary, Left Accent) projected cleanly over the car's existing livery.
    internal sealed class GraffitiOverlayBehaviour : MonoBehaviour
    {
        private static readonly int TextureProp = Shader.PropertyToID("_Texture");
        private static readonly int DestRectProp = Shader.PropertyToID("_UVDestRect");
        private static readonly int DrawOrderProp = Shader.PropertyToID("_DrawOrder");

        // Exact reflection accessors matching RioGrande/Patcher.cs
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, Material> HelperMaterial =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, Material>("_material");
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, IDisposable> ImageHandle =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, IDisposable>("_imageHandle");
        private static readonly AccessTools.FieldRef<ImageDecalProjectorHelper, Vector3> HelperDefinitionSize =
            AccessTools.FieldRefAccess<ImageDecalProjectorHelper, Vector3>("<DefinitionSize>k__BackingField");

        // Quaternion facing +X (Right side) and -X (Left side), identical to Railroader's side decals.
        private static readonly Quaternion RotRight = new Quaternion(0f, 0.707106769f, 0f, -0.707106769f);
        private static readonly Quaternion RotLeft = new Quaternion(0f, 0.707106769f, 0f, 0.707106769f);

        private sealed class Slot
        {
            public GameObject Go;
            public DecalProjector Projector;
            public ImageDecalProjectorHelper Helper;
            public float DrawOrder;
        }

        private Car _car;
        private CarPanelDef _panel;
        private IDisposable _kvoSub;
        private Slot _rightPrimary;
        private Slot _rightAccent;
        private Slot _leftPrimary;
        private Slot _leftAccent;

        public void Setup(Car car)
        {
            if (_car == car && _panel != null)
            {
                Refresh();
                return;
            }
            _car = car;
            _panel = GraffitiCatalog.PanelFor(car);

            _kvoSub?.Dispose();
            _kvoSub = null;
            if (_car?.KeyValueObject != null)
                _kvoSub = _car.KeyValueObject.Observe(CarGraffitiState.Key, _ => Refresh(), callInitial: false);

            Refresh();
        }

        private void OnDestroy()
        {
            _kvoSub?.Dispose();
            _kvoSub = null;
            DestroySlot(ref _rightPrimary);
            DestroySlot(ref _rightAccent);
            DestroySlot(ref _leftPrimary);
            DestroySlot(ref _leftAccent);
        }

        private static void DestroySlot(ref Slot slot)
        {
            if (slot != null)
            {
                if (slot.Go != null)
                    Object.Destroy(slot.Go);
                slot = null;
            }
        }

        public void Refresh()
        {
            if (_car == null || _car.BodyTransform == null)
                return;
            if (_panel == null)
                _panel = GraffitiCatalog.PanelFor(_car);
            if (_panel == null)
                return;

            var state = new CarGraffitiState(_car);
            state.Resolve(out SideSpec right, out SideSpec left);

            ApplySide(right, isRight: true, ref _rightPrimary, ref _rightAccent);
            ApplySide(left, isRight: false, ref _leftPrimary, ref _leftAccent);
        }

        private void ApplySide(SideSpec side, bool isRight, ref Slot primarySlot, ref Slot accentSlot)
        {
            if (string.IsNullOrEmpty(side.PrimaryId))
            {
                HideSlot(primarySlot);
            }
            else
            {
                Texture2D tex = GraffitiImages.Get(side.PrimaryId);
                GraffitiEntry entry = GraffitiCatalog.Find(side.PrimaryId);
                if (tex != null)
                {
                    ComputePrimaryRect(_panel, entry, side.Zone, side.Reach, isRight, out Vector3 pos, out Vector3 size, out float maxStretchX);
                    ApplyTextureToSlot(ref primarySlot, isRight ? "Graffiti_R_Main" : "Graffiti_L_Main",
                        isRight, pos, size, tex, side.Opacity, drawOrder: 8f, maxStretchX: maxStretchX);
                }
                else
                {
                    HideSlot(primarySlot);
                }
            }

            if (string.IsNullOrEmpty(side.AccentId))
            {
                HideSlot(accentSlot);
            }
            else
            {
                Texture2D tex = GraffitiImages.Get(side.AccentId);
                GraffitiEntry entry = GraffitiCatalog.Find(side.AccentId);
                if (tex != null)
                {
                    ComputeAccentRect(_panel, entry, side.Zone, side.PrimaryId, side.VariantSeed, isRight, out Vector3 pos, out Vector3 size);
                    float accentOpacity = Mathf.Clamp(side.Opacity * 0.96f, 0.30f, 1.0f);
                    ApplyTextureToSlot(ref accentSlot, isRight ? "Graffiti_R_Accent" : "Graffiti_L_Accent",
                        isRight, pos, size, tex, accentOpacity, drawOrder: 14f, maxStretchX: 1.15f);
                }
                else
                {
                    HideSlot(accentSlot);
                }
            }
        }

        private static void HideSlot(Slot slot)
        {
            if (slot?.Go != null && slot.Go.activeSelf)
                slot.Go.SetActive(false);
        }

        private void ApplyTextureToSlot(
            ref Slot slot,
            string name,
            bool isRight,
            Vector3 localPos,
            Vector3 size,
            Texture2D texture,
            float opacity,
            float drawOrder,
            float maxStretchX)
        {
            if (slot == null || slot.Go == null)
                slot = CreateSlot(name, isRight, localPos, size, drawOrder);
            if (slot == null)
                return;

            slot.Go.transform.localPosition = localPos;
            slot.Go.transform.localRotation = isRight ? RotRight : RotLeft;
            slot.Go.transform.localScale = Vector3.one;

            slot.Projector.size = size;
            slot.Projector.pivot = Vector3.zero;
            slot.Projector.startAngleFade = Mathf.Max(0f, _panel.AngleFade - 18f);
            slot.Projector.endAngleFade = _panel.AngleFade;
            HelperDefinitionSize(slot.Helper) = size;

            Material mat = HelperMaterial(slot.Helper);
            if (mat != null)
            {
                try { ImageHandle(slot.Helper)?.Dispose(); } catch (Exception) { }
                mat.SetTexture(TextureProp, texture);
                if (mat.HasProperty(DrawOrderProp))
                    mat.SetFloat(DrawOrderProp, drawOrder);

                // The projector's Y position & height are ALREADY sized flush to the car bottom sill
                // up to standing ground-reach (or full roofline for wholecars), so fill 100% vertically
                // (v0 = 0, h = 1) and allow graceful horizontal stretch up to maxStretchX so wide
                // freight pieces span boldly across 40ft/50ft/67ft cars instead of shrinking tiny!
                float picAspect = (float)texture.width / Mathf.Max(1, texture.height);
                float boxAspect = size.x / Mathf.Max(0.01f, size.y);
                float w;
                float h;
                if (picAspect * maxStretchX >= boxAspect)
                {
                    w = 1f;
                    h = picAspect > boxAspect * 1.25f ? Mathf.Clamp((boxAspect * 1.25f) / picAspect, 0.55f, 1f) : 1f;
                }
                else
                {
                    w = Mathf.Clamp((picAspect * maxStretchX) / boxAspect, 0.35f, 1f);
                    h = 1f;
                }
                float u0 = (1f - w) * 0.5f;
                float v0 = 0f; // flush to bottom sill!
                mat.SetVector(DestRectProp, new Vector4(u0, v0, w, h));

                // Matte aerosol paint finish with player-chosen freshness/opacity
                Vector4 paintParams = DecalProjectorHelper.DefaultDecalFinish;
                slot.Helper.SetPaint(new Color(1f, 1f, 1f, opacity), paintParams);
            }

            if (!slot.Go.activeSelf)
                slot.Go.SetActive(true);
        }

        private Slot CreateSlot(string name, bool isRight, Vector3 localPos, Vector3 size, float drawOrder)
        {
            CanvasDecalRenderer renderer = CanvasDecalRenderer.Shared;
            if (renderer == null || renderer.imageReferenceMaterial == null)
                return null;

            var go = new GameObject(name);
            go.SetActive(false);
            go.transform.SetParent(_car.BodyTransform, false);
            go.transform.localPosition = localPos;
            go.transform.localRotation = isRight ? RotRight : RotLeft;
            go.transform.localScale = Vector3.one;

            var projector = go.AddComponent<DecalProjector>();
            projector.size = size;
            projector.pivot = Vector3.zero;
            projector.renderingLayerMask = CarShaderHelper.CarRenderingLayer;
            projector.startAngleFade = Mathf.Max(0f, _panel.AngleFade - 18f);
            projector.endAngleFade = _panel.AngleFade;
            projector.drawDistance = 260f;
            projector.fadeScale = 0.9f;

            var helper = go.AddComponent<ImageDecalProjectorHelper>();
            helper.Configure(projector, renderer.imageReferenceMaterial, TextureProp, size);

            Material mat = HelperMaterial(helper);
            if (mat != null && mat.HasProperty(DrawOrderProp))
                mat.SetFloat(DrawOrderProp, drawOrder);

            return new Slot
            {
                Go = go,
                Projector = projector,
                Helper = helper,
                DrawOrder = drawOrder,
            };
        }

        private static void ComputePrimaryRect(
            CarPanelDef p,
            GraffitiEntry entry,
            PlacementZone zone,
            float reachOverride,
            bool isRight,
            out Vector3 pos,
            out Vector3 size,
            out float maxStretchX)
        {
            float len = p.Length;
            float h = p.Height;
            float zMin = p.ZMin;
            float zMax = p.ZMax;

            bool isWholecar = entry != null && entry.Role == "wholecar";
            bool isEnd2End = entry != null && entry.Role == "end2end";
            bool isAccentStyle = entry != null && entry.Role == "accent";

            // Resolve Auto zone: End-to-Ends, Wholecars, and Burners fill boldly across the car!
            PlacementZone resolved = zone;
            if (resolved == PlacementZone.Auto)
            {
                if (isWholecar || isEnd2End)
                    resolved = PlacementZone.Full;
                else if (isAccentStyle && p.DoorHalf > 0.25f)
                    resolved = PlacementZone.RightPanel;
                else
                    resolved = PlacementZone.Full;
            }

            // Realistic vertical reach from ground/ballast:
            //   - Wholecars climb all the way from bottom sill to eave (~96% of wall height)
            //   - Ground-reach End-to-Ends & Burners on tall boxcars/hoppers (h > 2.2m) climb ~58%-66%
            //     of the wall (human standing arm reach from the ballast, leaving upper car paint &
            //     reporting marks exposed above!), while on lower walls (gondolas, coaches, cabooses,
            //     tanks, flatcars) they fill ~90%-95% of the available side height!
            float autoReach;
            if (isWholecar)
            {
                autoReach = 0.96f;
            }
            else if (h > 2.25f)
            {
                // Tall boxcar / covered hopper / baggage car: standing arm reach (~1.75m - 2.05m above sill)
                autoReach = isEnd2End ? 0.62f : isAccentStyle ? 0.50f : 0.66f;
            }
            else if (h > 1.45f)
            {
                // Open hoppers / high-side gondolas / diesel hoods / tenders
                autoReach = isAccentStyle ? 0.68f : 0.86f;
            }
            else
            {
                // Low gondolas / coach window-down skirts / cabooses / tanks / flatcar sills
                autoReach = 0.94f;
            }

            float reach = reachOverride > 0.1f ? Mathf.Clamp(reachOverride, 0.35f, 1.0f) : autoReach;
            float targetH = Mathf.Max(0.24f, h * reach);

            float targetZ;
            float targetW;
            // Always sit DEAD FLUSH on the car's bottom sill (p.YMin), just like real ground-painted freight art!
            float targetY = p.YMin + targetH * 0.5f;

            if (resolved == PlacementZone.Full)
            {
                targetZ = p.CenterZ;
                targetW = len * (isWholecar || isEnd2End ? 0.97f : 0.90f);
                maxStretchX = isWholecar || isEnd2End ? 1.48f : 1.32f;
            }
            else if (resolved == PlacementZone.LeftPanel && len > 4.5f)
            {
                float split = p.DoorHalf > 0.25f ? p.DoorHalf * 0.7f : 0.1f;
                float a = zMin + 0.15f;
                float b = Mathf.Min(-split, p.CenterZ - 0.05f);
                if (b - a < 1.8f) { a = zMin + 0.15f; b = p.CenterZ; }
                targetZ = (a + b) * 0.5f;
                targetW = Mathf.Max(1.6f, b - a);
                maxStretchX = 1.25f;
            }
            else if (resolved == PlacementZone.RightPanel && len > 4.5f)
            {
                float split = p.DoorHalf > 0.25f ? p.DoorHalf * 0.7f : 0.1f;
                float a = Mathf.Max(split, p.CenterZ + 0.05f);
                float b = zMax - 0.15f;
                if (b - a < 1.8f) { a = p.CenterZ; b = zMax - 0.15f; }
                targetZ = (a + b) * 0.5f;
                targetW = Mathf.Max(1.6f, b - a);
                maxStretchX = 1.25f;
            }
            else
            {
                targetZ = p.CenterZ;
                targetW = len * 0.78f;
                maxStretchX = 1.28f;
            }

            // Raise small chalk monikers slightly off the bottom edge to natural chest/eye writing height
            if (isAccentStyle && h > 1.8f && reachOverride <= 0.1f)
                targetY = p.YMin + targetH * 0.5f + Mathf.Min(0.35f, h * 0.12f);

            // On symmetric cars, mirror Z on the -X side; on asymmetric locos (F7A, GP9, steam cabs), keep exact Z.
            float finalZ = (isRight || !p.Symmetric) ? targetZ : -targetZ;
            float sideX = isRight ? p.X : -p.X;

            pos = new Vector3(sideX, targetY, finalZ);
            size = new Vector3(Mathf.Max(0.4f, targetW), targetH, Mathf.Max(0.32f, p.Depth));
        }

        private static void ComputeAccentRect(CarPanelDef p, GraffitiEntry entry, PlacementZone primaryZone, string primaryId, int variantSeed, bool isRight, out Vector3 pos, out Vector3 size)
        {
            float len = p.Length;
            float h = p.Height;

            // Secondary moniker / yard tag: nicely readable, standing shoulder/eye level near a car end!
            float accentH = Mathf.Clamp(h * 0.44f, 0.26f, 1.25f);
            float accentW = Mathf.Clamp(accentH * (entry != null ? entry.Aspect : 1.6f), 0.9f, Mathf.Min(4.2f, len * 0.38f));

            float z;
            if (primaryZone == PlacementZone.LeftPanel)
                z = p.ZMax - accentW * 0.5f - 0.30f;
            else if (primaryZone == PlacementZone.RightPanel)
                z = p.ZMin + accentW * 0.5f + 0.30f;
            else
            {
                bool rightEnd = (variantSeed & 1) == 0;
                z = rightEnd
                    ? p.ZMax - accentW * 0.5f - 0.30f
                    : p.ZMin + accentW * 0.5f + 0.30f;
            }
            z = Mathf.Clamp(z, p.ZMin + accentW * 0.5f, p.ZMax - accentW * 0.5f);

            // If a full-length ground-reach end-to-end is underneath on a tall boxcar, tuck the moniker
            // right above the top reach line (where hobos & yard writers chalk near the ends/ladders)!
            GraffitiEntry primary = GraffitiCatalog.Find(primaryId);
            float y;
            if (primary != null && primary.Role == "end2end" && h > 2.2f)
                y = Mathf.Min(p.YMax - accentH * 0.5f - 0.12f, p.YMin + h * 0.62f + accentH * 0.30f);
            else
                y = p.YMin + accentH * 0.5f + Mathf.Min(0.28f, h * 0.10f);

            float finalZ = (isRight || !p.Symmetric) ? z : -z;
            float sideX = isRight ? p.X : -p.X;

            pos = new Vector3(sideX, y, finalZ);
            size = new Vector3(Mathf.Max(0.4f, accentW), Mathf.Max(0.22f, accentH), Mathf.Max(0.32f, p.Depth));
        }
    }
}

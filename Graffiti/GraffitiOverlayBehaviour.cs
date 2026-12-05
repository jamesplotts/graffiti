using System;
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

    // Lives on each Car and manages lazy-created URP DecalProjectors (Right/Left Main, Accent,
    // and up to 5 scattered small yard scribbles per side) projected cleanly over existing liveries.
    internal sealed class GraffitiOverlayBehaviour : MonoBehaviour
    {
        public const int MaxScribbles = 5;

        private static readonly int TextureProp = Shader.PropertyToID("_Texture");
        private static readonly int DestRectProp = Shader.PropertyToID("_UVDestRect");
        private static readonly int DrawOrderProp = Shader.PropertyToID("_DrawOrder");

        // Exact reflection accessors matching Railroader's ImageDecalProjectorHelper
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
        private readonly Slot[] _rightScribbles = new Slot[MaxScribbles];
        private readonly Slot[] _leftScribbles = new Slot[MaxScribbles];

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
            for (int i = 0; i < MaxScribbles; i++)
            {
                DestroySlot(ref _rightScribbles[i]);
                DestroySlot(ref _leftScribbles[i]);
            }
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

            ApplySide(right, isRight: true, ref _rightPrimary, ref _rightAccent, _rightScribbles);
            ApplySide(left, isRight: false, ref _leftPrimary, ref _leftAccent, _leftScribbles);
        }

        private void ApplySide(SideSpec side, bool isRight, ref Slot primarySlot, ref Slot accentSlot, Slot[] scribbleSlots)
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
                        isRight, pos, size, tex, side.Opacity, drawOrder: 8f, maxStretchX: maxStretchX, tiltDeg: 0f);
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
                        isRight, pos, size, tex, accentOpacity, drawOrder: 14f, maxStretchX: 1.15f, tiltDeg: 0f);
                }
                else
                {
                    HideSlot(accentSlot);
                }
            }

            // Scattered small yard scribbles (lazy-created ONLY when non-empty!)
            ScribbleSpec[] scribbles = side.Scribbles;
            int scCount = scribbles != null ? Math.Min(scribbles.Length, MaxScribbles) : 0;
            for (int i = 0; i < MaxScribbles; i++)
            {
                if (i >= scCount || string.IsNullOrEmpty(scribbles[i].Id))
                {
                    HideSlot(scribbleSlots[i]);
                    continue;
                }
                ScribbleSpec sc = scribbles[i];
                Texture2D tex = GraffitiImages.Get(sc.Id);
                GraffitiEntry entry = GraffitiCatalog.Find(sc.Id);
                if (tex != null)
                {
                    ComputeScribbleRect(_panel, entry, sc, isRight, out Vector3 pos, out Vector3 size);
                    ApplyTextureToSlot(ref scribbleSlots[i],
                        isRight ? $"Graffiti_R_Sc{i}" : $"Graffiti_L_Sc{i}",
                        isRight, pos, size, tex, sc.Opacity, drawOrder: 16f + i, maxStretchX: 1.08f, tiltDeg: sc.RotDeg);
                }
                else
                {
                    HideSlot(scribbleSlots[i]);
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
            float maxStretchX,
            float tiltDeg)
        {
            if (slot == null || slot.Go == null)
                slot = CreateSlot(name, isRight, localPos, size, drawOrder);
            if (slot == null)
                return;

            Quaternion baseRot = isRight ? RotRight : RotLeft;
            slot.Go.transform.localPosition = localPos;
            slot.Go.transform.localRotation = Math.Abs(tiltDeg) > 0.1f
                ? baseRot * Quaternion.Euler(0f, 0f, tiltDeg)
                : baseRot;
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
                float v0 = 0f;
                mat.SetVector(DestRectProp, new Vector4(u0, v0, w, h));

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

        private static void ComputeScribbleRect(CarPanelDef p, GraffitiEntry entry, ScribbleSpec sc, bool isRight, out Vector3 pos, out Vector3 size)
        {
            float len = p.Length;
            float h = p.Height;
            float aspect = entry != null ? Mathf.Clamp(entry.Aspect, 0.7f, 2.8f) : 1.4f;

            // Compact authentic hand-scrawled size (~0.24m..0.78m tall, clamped cleanly to fit flatcars too!)
            float maxH = Mathf.Min(0.78f, h * 0.84f);
            float scH = Mathf.Clamp(h * sc.Scale, Mathf.Min(0.24f, maxH), maxH);
            float scW = Mathf.Clamp(scH * aspect, 0.28f, Mathf.Min(1.55f, len * 0.22f));

            float rawZ = p.CenterZ + sc.NormZ * len;
            float rawY = p.YMin + sc.NormY * h;

            float minZ = p.ZMin + scW * 0.54f;
            float maxZ = p.ZMax - scW * 0.54f;
            float z = minZ < maxZ ? Mathf.Clamp(rawZ, minZ, maxZ) : p.CenterZ;

            float minY = p.YMin + scH * 0.54f;
            float maxY = p.YMax - scH * 0.54f;
            float y = minY < maxY ? Mathf.Clamp(rawY, minY, maxY) : p.CenterY;

            float finalZ = (isRight || !p.Symmetric) ? z : -z;
            float sideX = isRight ? p.X : -p.X;

            pos = new Vector3(sideX, y, finalZ);
            size = new Vector3(Mathf.Max(0.26f, scW), Mathf.Max(0.20f, scH), Mathf.Max(0.32f, p.Depth));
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
            bool isAccentStyle = entry != null && (entry.Role == "accent" || entry.Role == "scribble");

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

            float autoReach;
            if (isWholecar)
                autoReach = 0.96f;
            else if (h > 2.25f)
                autoReach = isEnd2End ? 0.62f : isAccentStyle ? 0.45f : 0.66f;
            else if (h > 1.45f)
                autoReach = isAccentStyle ? 0.65f : 0.86f;
            else
                autoReach = 0.94f;

            float reach = reachOverride > 0.1f ? Mathf.Clamp(reachOverride, 0.35f, 1.0f) : autoReach;
            float targetH = Mathf.Max(0.24f, h * reach);

            float targetZ;
            float targetW;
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

            if (isAccentStyle && h > 1.8f && reachOverride <= 0.1f)
                targetY = p.YMin + targetH * 0.5f + Mathf.Min(0.35f, h * 0.12f);

            float finalZ = (isRight || !p.Symmetric) ? targetZ : -targetZ;
            float sideX = isRight ? p.X : -p.X;

            pos = new Vector3(sideX, targetY, finalZ);
            size = new Vector3(Mathf.Max(0.4f, targetW), targetH, Mathf.Max(0.32f, p.Depth));
        }

        private static void ComputeAccentRect(CarPanelDef p, GraffitiEntry entry, PlacementZone primaryZone, string primaryId, int variantSeed, bool isRight, out Vector3 pos, out Vector3 size)
        {
            float len = p.Length;
            float h = p.Height;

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

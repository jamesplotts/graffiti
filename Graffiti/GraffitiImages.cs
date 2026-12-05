using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Graffiti
{
    // Lazy-loads graffiti PNGs from <ModDirectory>/Images on demand so startup is instant
    // and only textures actually shown on cars in the world occupy GPU memory.
    internal static class GraffitiImages
    {
        private static string _directory;
        private static readonly Dictionary<string, Texture2D> Cache = new Dictionary<string, Texture2D>(StringComparer.OrdinalIgnoreCase);

        private static readonly MethodInfo LoadImageMethod =
            Type.GetType("UnityEngine.ImageConversion, UnityEngine.ImageConversionModule")
                ?.GetMethod("LoadImage", new[] { typeof(Texture2D), typeof(byte[]), typeof(bool) });

        public static void Initialize(string modDirectory)
        {
            _directory = Path.Combine(modDirectory, "Images");
        }

        public static Texture2D Get(string id)
        {
            if (string.IsNullOrEmpty(id) || _directory == null)
                return null;
            GraffitiEntry entry = GraffitiCatalog.Find(id);
            string file = entry != null ? entry.File : (id.EndsWith(".png", StringComparison.OrdinalIgnoreCase) ? id : id + ".png");

            if (Cache.TryGetValue(file, out Texture2D cached) && cached != null)
                return cached;

            string path = Path.Combine(_directory, file);
            if (file.Contains("/") || file.Contains("\\") || !File.Exists(path))
                return null;

            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true)
            {
                name = "Graffiti " + file,
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Trilinear,
                anisoLevel = 4,
            };

            if (LoadImageMethod == null || !(bool)LoadImageMethod.Invoke(null, new object[] { texture, File.ReadAllBytes(path), false }))
            {
                Object.Destroy(texture);
                ModEntry.Log?.Error("Graffiti: couldn't load image " + path);
                return null;
            }

            texture.Apply(true, true);
            Cache[file] = texture;
            return texture;
        }

        public static void Unload()
        {
            foreach (Texture2D tex in Cache.Values)
            {
                if (tex != null)
                    Object.Destroy(tex);
            }
            Cache.Clear();
            _directory = null;
        }
    }
}

using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Graffiti
{
    // Lazy-loads graffiti PNG/JPG files from <ModDirectory>/Images and user Custom folders on demand
    // so startup is instant and only textures actually shown on cars occupy GPU memory.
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
            string cacheKey;
            string path;

            if (entry != null && !string.IsNullOrEmpty(entry.FullPath))
            {
                cacheKey = "custom:" + entry.Id;
                path = entry.FullPath;
                if (!File.Exists(path))
                    return null;
            }
            else
            {
                string file = entry != null ? entry.File : (id.EndsWith(".png", StringComparison.OrdinalIgnoreCase) ? id : id + ".png");
                if (file.Contains("/") || file.Contains("\\"))
                    return null;
                cacheKey = file;
                path = Path.Combine(_directory, file);
                if (!File.Exists(path))
                    return null;
            }

            if (Cache.TryGetValue(cacheKey, out Texture2D cached) && cached != null)
                return cached;

            var texture = new Texture2D(2, 2, TextureFormat.RGBA32, true)
            {
                name = "Graffiti " + cacheKey,
                wrapMode = TextureWrapMode.Clamp,
                filterMode = FilterMode.Trilinear,
                anisoLevel = 4,
            };

            try
            {
                byte[] bytes = File.ReadAllBytes(path);
                if (LoadImageMethod == null || !(bool)LoadImageMethod.Invoke(null, new object[] { texture, bytes, false }))
                {
                    Object.Destroy(texture);
                    ModEntry.Log?.Error("Graffiti: couldn't load image " + path);
                    return null;
                }
            }
            catch (Exception ex)
            {
                Object.Destroy(texture);
                ModEntry.Log?.Error("Graffiti: failed reading image " + path + ": " + ex.Message);
                return null;
            }

            texture.Apply(true, true);
            Cache[cacheKey] = texture;
            return texture;
        }

        // Evicts cached custom textures so edited/replaced user PNGs update immediately on Reload Custom.
        public static void ClearCustomCache()
        {
            var toRemove = new List<string>();
            foreach (var kv in Cache)
            {
                if (kv.Key.StartsWith("custom:", StringComparison.OrdinalIgnoreCase))
                {
                    if (kv.Value != null)
                        Object.Destroy(kv.Value);
                    toRemove.Add(kv.Key);
                }
            }
            foreach (string k in toRemove)
                Cache.Remove(k);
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

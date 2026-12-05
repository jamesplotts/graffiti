using Railroader.Modding;

namespace Graffiti
{
    // Entry point for Railroader's built-in mod loader (0.6+).
    // Must not touch Harmony types directly: they only resolve after HarmonyResolver is installed.
    public sealed class ModEntry : IModEntryPoint
    {
        internal static IModLogger Log;
        internal static string ModDirectory;

        public void OnModLoad(IModContext context)
        {
            Log = context.Log;
            ModDirectory = context.ModDirectory;
            HarmonyResolver.Install(context.ModDirectory);
            GraffitiCatalog.Load(context.ModDirectory);
            GraffitiImages.Initialize(context.ModDirectory);
            Patcher.Patch(context.ModIdentifier);
            GraffitiManager.AttachToLoadedCars();
        }

        public void OnModUnload()
        {
            GraffitiWindow.CloseIfOpen();
            GraffitiManager.RemoveFromLoadedCars();
            Patcher.Unpatch();
            GraffitiImages.Unload();
            GraffitiCatalog.Unload();
            ModDirectory = null;
            Log = null;
        }
    }
}

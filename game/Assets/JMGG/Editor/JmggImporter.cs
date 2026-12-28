using System.Linq;
using UnityEditor;
using UnityEngine;

namespace JMGG.EditorTools
{
    /// <summary>JMGG 폴더의 모델, 아이콘, 텍스처를 가져올 때 설정을 맞춘다. 새 모델을 같은 이름으로 덮어써도 그대로 적용된다.</summary>
    public class JmggImporter : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            if (!assetPath.Contains("/JMGG/Characters/")) return;
            var m = (ModelImporter)assetImporter; m.animationType = ModelImporterAnimationType.Generic; m.importCameras = m.importLights = false;
        }
        void OnPreprocessAnimation()
        {
            if (!assetPath.Contains("/JMGG/Characters/")) return;
            var m = (ModelImporter)assetImporter; var clips = m.defaultClipAnimations;
            foreach (var c in clips) { c.name = c.takeName.Split('|', '_').Last(); c.loopTime = c.name == "Idle" || c.name == "Run"; }
            m.clipAnimations = clips;
        }
        void OnPreprocessTexture()
        {
            var t = (TextureImporter)assetImporter;
            if (assetPath.Contains("/JMGG/Icons/")) { t.textureType = TextureImporterType.Sprite; t.spriteImportMode = SpriteImportMode.Single; t.mipmapEnabled = true; t.maxTextureSize = assetPath.Contains("/Portraits/") ? 1024 : 256; }
            else if (assetPath.Contains("/JMGG/FX/")) { t.alphaIsTransparency = true; t.wrapMode = TextureWrapMode.Clamp; }
            else if (assetPath.Contains("/JMGG/Characters/")) { t.mipmapEnabled = false; t.wrapMode = TextureWrapMode.Clamp; t.textureCompression = TextureImporterCompression.Uncompressed; }
        }
    }
}

using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace JMGG.EditorTools
{
    /// <summary>JMGG 폴더의 모델, 아이콘, 텍스처를 넣을 때 설정을 맞춘다.</summary>
    public class JmggImporter : AssetPostprocessor
    {
        void OnPreprocessModel()
        {
            if (!assetPath.Contains("/JMGG/Characters/")) return;
            var m = (ModelImporter)assetImporter; m.animationType = ModelImporterAnimationType.Generic; m.materialImportMode = ModelImporterMaterialImportMode.None; m.importCameras = m.importLights = false;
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
            if (assetPath.Contains("/JMGG/Icons/")) { t.textureType = TextureImporterType.Sprite; t.mipmapEnabled = false; }
            else if (assetPath.Contains("/JMGG/FX/")) { t.alphaIsTransparency = true; t.wrapMode = TextureWrapMode.Clamp; }
            else if (assetPath.Contains("/JMGG/Characters/")) { t.mipmapEnabled = false; t.wrapMode = TextureWrapMode.Clamp; t.textureCompression = TextureImporterCompression.Uncompressed; }
        }
    }

    public static class JmggSetup
    {
        static readonly string[] Names = { "Falconer", "Swiftblade", "Alchemist", "Bulwark", "Gladiator", "Bard" };
        static readonly string[] Clips = { "Idle", "Run", "Attack", "Skill", "Ultimate", "Death" };

        [MenuItem("JMGG/캐릭터 프리팹 만들기")]
        public static void BuildPrefabs()
        {
            var guid = AssetDatabase.FindAssets("JmggSetup t:MonoScript").FirstOrDefault(); if (guid == null) return;
            string root = Path.GetDirectoryName(Path.GetDirectoryName(AssetDatabase.GUIDToAssetPath(guid))).Replace('\\', '/');
            if (!AssetDatabase.IsValidFolder(root + "/Prefabs")) AssetDatabase.CreateFolder(root, "Prefabs");
            foreach (var n in Names) Build(root, n);
            AssetDatabase.SaveAssets(); Debug.Log("JMGG: 캐릭터 프리팹 6개를 " + root + "/Prefabs 에 만들었습니다.");
        }

        static Material MakeMaterial(string path, Texture2D tex, float metallic, float smooth, bool glow)
        {
            var urp = Shader.Find("Universal Render Pipeline/Lit"); bool useUrp = UnityEngine.Rendering.GraphicsSettings.currentRenderPipeline != null && urp != null;
            var m = AssetDatabase.LoadAssetAtPath<Material>(path); if (m == null) { m = new Material(useUrp ? urp : Shader.Find("Standard")); AssetDatabase.CreateAsset(m, path); } else m.shader = useUrp ? urp : Shader.Find("Standard");
            m.SetTexture(useUrp ? "_BaseMap" : "_MainTex", tex); m.SetFloat("_Metallic", metallic); m.SetFloat(useUrp ? "_Smoothness" : "_Glossiness", smooth);
            if (glow) { m.EnableKeyword("_EMISSION"); m.SetTexture("_EmissionMap", tex); m.SetColor("_EmissionColor", Color.white * 1.2f); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; }
            EditorUtility.SetDirty(m); return m;
        }

        static void Build(string root, string n)
        {
            string dir = root + "/Characters/" + n + "/", fbx = dir + n + ".fbx"; var model = AssetDatabase.LoadAssetAtPath<GameObject>(fbx);
            if (model == null) { Debug.LogError("JMGG: 모델이 없습니다: " + fbx); return; }
            var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(dir + n + "_Palette.png");
            var mats = new[] { MakeMaterial(dir + n + "_Main.mat", tex, 0, .25f, false), MakeMaterial(dir + n + "_Metal.mat", tex, .8f, .66f, false), MakeMaterial(dir + n + "_Glow.mat", tex, 0, .6f, true) };
            string ctrlPath = dir + n + ".controller"; AssetDatabase.DeleteAsset(ctrlPath); var ctrl = AnimatorController.CreateAnimatorControllerAtPath(ctrlPath);
            ctrl.AddParameter("Speed", AnimatorControllerParameterType.Float); var sm = ctrl.layers[0].stateMachine;
            var clips = AssetDatabase.LoadAllAssetsAtPath(fbx).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__preview")).ToDictionary(c => c.name);
            var states = Clips.Where(clips.ContainsKey).ToDictionary(c => c, c => { var s = sm.AddState(c); s.motion = clips[c]; return s; });
            if (states.Count < Clips.Length) { Debug.LogError("JMGG: " + n + " 동작이 모자랍니다. 찾은 동작: " + string.Join(", ", clips.Keys)); return; }
            sm.defaultState = states["Idle"];
            var run = states["Idle"].AddTransition(states["Run"]); run.AddCondition(AnimatorConditionMode.Greater, .1f, "Speed"); run.hasExitTime = false; run.duration = .1f;
            var stop = states["Run"].AddTransition(states["Idle"]); stop.AddCondition(AnimatorConditionMode.Less, .1f, "Speed"); stop.hasExitTime = false; stop.duration = .12f;
            foreach (var c in new[] { "Attack", "Skill", "Ultimate" }) { var back = states[c].AddTransition(states["Idle"]); back.hasExitTime = true; back.exitTime = .92f; back.duration = .12f; }
            var go = (GameObject)PrefabUtility.InstantiatePrefab(model); var r = go.GetComponentInChildren<SkinnedMeshRenderer>();
            r.sharedMaterials = mats.Take(r.sharedMesh.subMeshCount).ToArray(); r.updateWhenOffscreen = true;
            var an = go.GetComponent<Animator>(); if (an == null) an = go.AddComponent<Animator>(); an.runtimeAnimatorController = ctrl; an.applyRootMotion = false;
            go.AddComponent<CharacterSkillTester>().characterId = n;
            PrefabUtility.SaveAsPrefabAsset(go, root + "/Prefabs/" + n + ".prefab"); Object.DestroyImmediate(go);
        }
    }
}

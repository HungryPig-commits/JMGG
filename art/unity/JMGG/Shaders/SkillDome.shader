Shader "JMGG/SkillDome"
{
    Properties { _Color ("Color", Color) = (1,1,1,1) _Ground ("Ground", Float) = 0 }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "IgnoreProjector"="True" }
        Blend SrcAlpha One ZWrite Off Cull Off Lighting Off
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float4 _Color; float _Ground;
            struct v2f { float4 pos : SV_POSITION; float3 n : TEXCOORD0; float3 w : TEXCOORD1; };
            v2f vert (appdata_base v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.n = UnityObjectToWorldNormal(v.normal); o.w = mul(unity_ObjectToWorld, v.vertex).xyz; return o; }
            float4 frag (v2f i) : SV_Target
            {
                float h = i.w.y - _Ground; clip(h - .02);
                float f = pow(1 - abs(dot(normalize(i.n), normalize(_WorldSpaceCameraPos - i.w))), 2.4);
                return float4(_Color.rgb, _Color.a * (f * .95 + .05) + _Color.a * .5 * exp(-h * 9));
            }
            ENDCG
        }
    }
}

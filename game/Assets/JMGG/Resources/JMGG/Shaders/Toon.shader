// 캐릭터, 몬스터, 바닥에 쓰는 단순한 셰이더. 조명을 직접 계산해서 렌더 파이프라인을 바꿔도 그대로 보인다.
Shader "JMGG/Toon"
{
    Properties { _MainTex ("Texture", 2D) = "white" {} _Color ("Color", Color) = (1,1,1,1) _Shine ("Shine", Range(0,1)) = 0 _Glow ("Glow", Range(0,2)) = 0 _Flash ("Flash", Color) = (1,1,1,0) }
    SubShader
    {
        Tags { "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex; float4 _MainTex_ST, _Color, _Flash; float _Shine, _Glow;
            struct v2f { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 n : TEXCOORD1; float3 w : TEXCOORD2; };
            v2f vert (appdata_base v) { v2f o; o.pos = UnityObjectToClipPos(v.vertex); o.uv = TRANSFORM_TEX(v.texcoord, _MainTex); o.n = UnityObjectToWorldNormal(v.normal); o.w = mul(unity_ObjectToWorld, v.vertex).xyz; return o; }
            float4 frag (v2f i) : SV_Target
            {
                float3 n = normalize(i.n), view = normalize(_WorldSpaceCameraPos - i.w), sun = normalize(float3(-.45, .8, -.4));
                float3 c = tex2D(_MainTex, i.uv).rgb * _Color.rgb;
                float d = dot(n, sun) * .5 + .5, lit = lerp(d, smoothstep(.35, .75, d), .5);
                float3 col = c * lerp(float3(.34, .36, .5), float3(1.08, 1.02, .94), lit);
                col += c * _Glow + _Shine * pow(saturate(dot(n, normalize(sun + view))), 40) + c * .35 * pow(1 - saturate(dot(n, view)), 3);
                return float4(lerp(col, _Flash.rgb, _Flash.a), 1);
            }
            ENDCG
        }
    }
}

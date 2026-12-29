using System;

namespace JMGG.Core
{
    /// <summary>바닥 위의 좌표. x는 오른쪽, y는 화면 위쪽(유니티의 z)이다.</summary>
    public struct V2
    {
        public float x, y;
        public V2(float x, float y) { this.x = x; this.y = y; }
        public static V2 operator +(V2 a, V2 b) => new V2(a.x + b.x, a.y + b.y);
        public static V2 operator -(V2 a, V2 b) => new V2(a.x - b.x, a.y - b.y);
        public static V2 operator *(V2 a, float k) => new V2(a.x * k, a.y * k);
        public float Len => (float)Math.Sqrt(x * x + y * y);
        public V2 Norm { get { float l = Len; return l < 1e-5f ? new V2(0, 1) : new V2(x / l, y / l); } }
        public V2 Right => new V2(y, -x);
        public static float Dist(V2 a, V2 b) => (a - b).Len;
        public static float Dot(V2 a, V2 b) => a.x * b.x + a.y * b.y;
        public static float Cross(V2 a, V2 b) => a.x * b.y - a.y * b.x;
        public static V2 Lerp(V2 a, V2 b, float t) => a + (b - a) * t;
        /// <summary>각도(도). 0이면 화면 위쪽, 90이면 오른쪽.</summary>
        public static V2 FromAngle(float deg) { double r = deg * Math.PI / 180; return new V2((float)Math.Sin(r), (float)Math.Cos(r)); }

        /// <summary>점 p에서 선분 ab까지의 거리.</summary>
        public static float DistToSegment(V2 p, V2 a, V2 b)
        {
            var d = b - a; float l2 = Dot(d, d);
            float t = l2 < 1e-6f ? 0 : Math.Max(0, Math.Min(1, Dot(p - a, d) / l2));
            return Dist(p, a + d * t);
        }
        public static bool SegmentsCross(V2 a, V2 b, V2 c, V2 d)
        {
            float s1 = Cross(b - a, c - a), s2 = Cross(b - a, d - a), s3 = Cross(d - c, a - c), s4 = Cross(d - c, b - c);
            return s1 * s2 < 0 && s3 * s4 < 0;
        }
    }
}

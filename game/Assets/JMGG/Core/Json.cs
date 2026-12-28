using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace JMGG.Core
{
    /// <summary>능력치 표(spec.json)를 읽는 작은 JSON 해석기. 한글 키를 그대로 쓴다.</summary>
    public class Json
    {
        readonly object value;
        Json(object v) { value = v; }

        public Json this[string key] => value is Dictionary<string, object> d && d.TryGetValue(key, out var v) ? new Json(v) : throw new KeyNotFoundException("능력치 표에 없는 항목입니다: " + key);
        public Json this[int i] => new Json(((List<object>)value)[i]);
        public bool Has(string key) => value is Dictionary<string, object> d && d.ContainsKey(key);
        public int Count => value is List<object> l ? l.Count : value is Dictionary<string, object> d ? d.Count : 0;
        public IEnumerable<string> Keys => ((Dictionary<string, object>)value).Keys;
        public float F => (float)(double)value;
        public int I => (int)Math.Round((double)value);
        public string S => (string)value;
        public float[] Floats { get { var a = new float[Count]; for (int i = 0; i < a.Length; i++) a[i] = this[i].F; return a; } }

        public static Json Parse(string text) { int i = 0; var v = Value(text, ref i); return new Json(v); }

        static void Skip(string s, ref int i) { while (i < s.Length && (char.IsWhiteSpace(s[i]) || s[i] == '\uFEFF')) i++; }

        static object Value(string s, ref int i)
        {
            Skip(s, ref i);
            switch (s[i])
            {
                case '{':
                    var d = new Dictionary<string, object>(); i++;
                    for (Skip(s, ref i); s[i] != '}'; Skip(s, ref i))
                    {
                        if (s[i] == ',') { i++; Skip(s, ref i); }
                        string k = Text(s, ref i); Skip(s, ref i);
                        if (s[i++] != ':') throw new FormatException("JSON " + i + "번째 글자에 ':'가 필요합니다.");
                        d[k] = Value(s, ref i);
                    }
                    i++; return d;
                case '[':
                    var l = new List<object>(); i++;
                    for (Skip(s, ref i); s[i] != ']'; Skip(s, ref i)) { if (s[i] == ',') i++; l.Add(Value(s, ref i)); }
                    i++; return l;
                case '"': return Text(s, ref i);
                case 't': i += 4; return true;
                case 'f': i += 5; return false;
                case 'n': i += 4; return null;
                default:
                    int b = i; while (i < s.Length && "+-.eE0123456789".IndexOf(s[i]) >= 0) i++;
                    return double.Parse(s.Substring(b, i - b), CultureInfo.InvariantCulture);
            }
        }

        static string Text(string s, ref int i)
        {
            var b = new StringBuilder(); i++;
            while (s[i] != '"')
            {
                char c = s[i++];
                if (c != '\\') { b.Append(c); continue; }
                c = s[i++];
                switch (c)
                {
                    case 'n': b.Append('\n'); break;
                    case 't': b.Append('\t'); break;
                    case 'r': b.Append('\r'); break;
                    case 'u': b.Append((char)Convert.ToInt32(s.Substring(i, 4), 16)); i += 4; break;
                    default: b.Append(c); break;
                }
            }
            i++; return b.ToString();
        }
    }
}

#version 330

// The level fragment shader. The static level is lit by a lightmap baked in
// Blender: every lamp's direct light, its soft shadows and the light bounced
// between surfaces. Moving props have no lightmap, so they are lit by the four
// room lamps directly. Both share one Cook-Torrance highlight, a filmic tone
// map, and the colour, roughness/metal and normal maps raylib bound from glTF.

in vec3 fragPosition;
in vec2 fragTexCoord;
in vec2 fragTexCoord2;
in vec3 fragNormal;
in vec3 fragTangent;
in vec3 fragBitangent;

uniform sampler2D texture0; // albedo (sRGB)
uniform sampler2D texture1; // metalness
uniform sampler2D texture2; // normal (OpenGL)
uniform sampler2D texture3; // roughness
uniform sampler2D lightmap; // baked light (sRGB, scaled by LIGHT_RANGE)
uniform int baked;          // 1 while drawing the lightmapped level
uniform vec4 colDiffuse;
uniform vec3 viewPos;
uniform vec3 lightPos[4];
uniform vec3 lightColor[4];

out vec4 finalColor;

const float PI = 3.14159265359;
const float LIGHT_RANGE = 4.0; // must match build_level.py

float distribution_ggx(float ndh, float rough)
{
    float a = rough * rough;
    float a2 = a * a;
    float d = ndh * ndh * (a2 - 1.0) + 1.0;
    return a2 / (PI * d * d + 0.0001);
}

float geometry_smith(float ndv, float ndl, float rough)
{
    float k = (rough + 1.0) * (rough + 1.0) / 8.0;
    return (ndv / (ndv * (1.0 - k) + k)) * (ndl / (ndl * (1.0 - k) + k));
}

vec3 fresnel(float ct, vec3 f0)
{
    return f0 + (1.0 - f0) * pow(clamp(1.0 - ct, 0.0, 1.0), 5.0);
}

vec3 surface_normal()
{
    vec3 m = texture(texture2, fragTexCoord).rgb * 2.0 - 1.0;
    mat3 tbn = mat3(normalize(fragTangent), normalize(fragBitangent), normalize(fragNormal));
    return normalize(tbn * m);
}

// One lamp's diffuse and highlight, and how much relief the normal map adds.
void one_light(int i, vec3 n, vec3 v, vec3 f0, float rough, out vec3 diff, out vec3 spec, out vec2 relief)
{
    vec3 ld = lightPos[i] - fragPosition;
    float dist = length(ld);
    vec3 l = ld / dist;
    vec3 h = normalize(v + l);
    float ndl = max(dot(n, l), 0.0);
    float ndv = max(dot(n, v), 0.001);
    float atten = 1.0 / (1.0 + 0.035 * dist * dist);
    vec3 fr = fresnel(max(dot(h, v), 0.0), f0);
    vec3 radiance = lightColor[i] * 4.0 * atten;
    spec = distribution_ggx(max(dot(n, h), 0.0), rough) * geometry_smith(ndv, ndl, rough) * fr
           / (4.0 * ndv * ndl + 0.001) * radiance * ndl;
    diff = (1.0 - fr) / PI * radiance * ndl;
    relief = vec2(ndl, max(dot(normalize(fragNormal), l), 0.0)) * atten;
}

vec3 tone_map(vec3 x)
{
    return clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0, 1.0);
}

void main()
{
    vec3 albedo = pow(texture(texture0, fragTexCoord).rgb, vec3(2.2)) * colDiffuse.rgb;
    vec4 orm = texture(texture3, fragTexCoord);
    float rough = clamp(orm.g, 0.3, 1.0);
    float metal = texture(texture1, fragTexCoord).r;
    vec3 n = surface_normal();
    vec3 v = normalize(viewPos - fragPosition);
    vec3 f0 = mix(vec3(0.04), albedo, metal);
    vec3 diff = vec3(0.0);
    vec3 spec = vec3(0.0);
    vec2 relief = vec2(0.0);
    for (int i = 0; i < 4; i++) {
        vec3 d, s;
        vec2 r;
        one_light(i, n, v, f0, rough, d, s, r);
        diff += d;
        spec += s;
        relief += r;
    }
    vec3 sky = mix(vec3(0.05, 0.05, 0.06), vec3(0.32, 0.31, 0.29), reflect(-v, n).y * 0.5 + 0.5);
    vec3 color;
    vec3 base = albedo * (1.0 - metal * 0.45);
    vec3 gloss = sky * f0 * (1.0 - rough * 0.7);
    if (baked == 1) {
        vec3 light = pow(texture(lightmap, fragTexCoord2).rgb, vec3(2.2)) * LIGHT_RANGE;
        float shade = clamp(dot(light, vec3(0.333)) * 2.0, 0.0, 1.0);
        float bump = mix(1.0, clamp(relief.x / max(relief.y, 0.02), 0.5, 1.5), 0.6);
        color = base * light * bump + spec * shade + gloss * (0.3 + light);
    } else {
        color = base * (diff * PI * 0.22 + 0.06) + spec * 0.5 + gloss * 0.5;
    }
    finalColor = vec4(pow(tone_map(color), vec3(1.0 / 2.2)), 1.0);
}

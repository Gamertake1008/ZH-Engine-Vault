"""TEST-ONLY, nie einchecken. Nach zaehl-partikel-apply.py einspielen. Misst mit __rdtsc (billig) die Teile von
ParticleSystem::update und doParticles je Bild und haengt sie an die ZH_TEST_PZAEHL-Zeile an (in Takten):
wind, sichtbarkeit, lage, ausstoss, schleife, ausgestossen | cull, textur, rest_je_system | systeme_mit_ausstoss."""
import sys
root = sys.argv[1]

def patch(rel, edits):
    p = root + '/' + rel
    t = open(p, 'rb').read().decode('latin-1')
    crlf = '\r\n' in t
    t = t.replace('\r\n', '\n')
    for a, b in edits:
        assert t.count(a) == 1, (rel, t.count(a), a[:60])
        t = t.replace(a, b)
    if crlf:
        t = t.replace('\n', '\r\n')
    open(p, 'wb').write(t.encode('latin-1'))

PS = 'Core/GameEngine/Source/GameClient/System/ParticleSys.cpp'
patch(PS, [
    ('Bool ParticleSystem::update( Int localPlayerIndex  )\n{\n',
     'unsigned long long g_zhT[16]; // ZH-Test TEST-ONLY\n#include <intrin.h>\n'
     'Bool ParticleSystem::update( Int localPlayerIndex  )\n{\n\tunsigned long long zhT0 = __rdtsc(); // ZH-Test\n'),
    ('\tif (m_windMotion != ParticleSystemInfo::WIND_MOTION_NOT_USED )\n\t\tupdateWindMotion();\n',
     '\tif (m_windMotion != ParticleSystemInfo::WIND_MOTION_NOT_USED )\n\t\tupdateWindMotion();\n'
     '\t{ unsigned long long t = __rdtsc(); g_zhT[0] += t - zhT0; zhT0 = t; } // ZH-Test\n'),
    ('\tVisibilityState visibilityState = updateVisibility(localPlayerIndex);\n',
     '\tVisibilityState visibilityState = updateVisibility(localPlayerIndex);\n'
     '\t{ unsigned long long t = __rdtsc(); g_zhT[1] += t - zhT0; zhT0 = t; } // ZH-Test\n'),
    ('\tupdateTransform();\n\n\t//\n\t// Generate new particles',
     '\tupdateTransform();\n\t{ unsigned long long t = __rdtsc(); g_zhT[2] += t - zhT0; zhT0 = t; } // ZH-Test\n\n\t//\n\t// Generate new particles'),
    ('\t\t\t\t\t// compute next burst delay\n',
     '\t\t\t\t\t++g_zhT[9]; g_zhT[5] += count; // ZH-Test\n\t\t\t\t\t// compute next burst delay\n'),
    ('\tconst UnsignedInt updateStamp = TheParticleSystemManager->getUpdateStamp();\n\tParticle *p = m_systemParticlesHead;\n',
     '\t{ unsigned long long t = __rdtsc(); g_zhT[3] += t - zhT0; zhT0 = t; } // ZH-Test\n'
     '\tconst UnsignedInt updateStamp = TheParticleSystemManager->getUpdateStamp();\n\tParticle *p = m_systemParticlesHead;\n'),
    ('\t// If we have been "destroyed", wait for all of our particles to die off,\n',
     '\t{ unsigned long long t = __rdtsc(); g_zhT[4] += t - zhT0; zhT0 = t; } // ZH-Test\n'
     '\t// If we have been "destroyed", wait for all of our particles to die off,\n'),
])

WP = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DParticleSys.cpp'
patch(WP, [
    ('\t\t// TheSuperHackers @performance Mauller 16/08/2026 Skip processing particle system if no particles are in view.\n\t\tUnsignedInt particleCount = 0;\n',
     '\t\tunsigned long long zhC0 = __rdtsc(); // ZH-Test\n'
     '\t\t// TheSuperHackers @performance Mauller 16/08/2026 Skip processing particle system if no particles are in view.\n\t\tUnsignedInt particleCount = 0;\n'),
    ('\t\t// Particle system has no particles on screen\n\t\tif (particleCount == 0)\n\t\t\tcontinue;\n',
     '\t\t{ unsigned long long t = __rdtsc(); g_zhT[6] += t - zhC0; zhC0 = t; } // ZH-Test\n'
     '\t\t// Particle system has no particles on screen\n\t\tif (particleCount == 0)\n\t\t\tcontinue;\n'),
    ('\t\tconst ParticleSystemInfo::ParticleShaderType shaderType = sys->getShaderType();\n\t\tRectClass uvRect(0.0f, 0.0f, 1.0f, 1.0f);\n',
     '\t\tconst ParticleSystemInfo::ParticleShaderType shaderType = sys->getShaderType();\n\t\tRectClass uvRect(0.0f, 0.0f, 1.0f, 1.0f);\n'
     '\t\t{ unsigned long long t = __rdtsc(); g_zhT[7] += t - zhC0; } // ZH-Test\n'),
    ('\t\textern unsigned g_zhTestPoolVerts, g_zhTestPoolPolys, g_zhTestPools;\n',
     '\t\textern unsigned g_zhTestPoolVerts, g_zhTestPoolPolys, g_zhTestPools;\n\t\textern unsigned long long g_zhT[16];\n'),
    ('\t\t\tfflush(zhF);\n',
     '\t\t\tfprintf(zhF, "T,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu,%llu\\n", g_zhT[0], g_zhT[1], g_zhT[2], g_zhT[3], g_zhT[4], g_zhT[5], g_zhT[6], g_zhT[7], g_zhT[9]);\n'
     '\t\t\tfor (int zi = 0; zi < 16; ++zi) g_zhT[zi] = 0;\n'
     '\t\t\tstatic Bool zhNamen = FALSE;\n'
     '\t\t\tif (!zhNamen && TheParticleSystemManager->getParticleSystemCount() > 20000) {\n'
     '\t\t\t\tzhNamen = TRUE; std::map<std::string, int> zhM; std::map<std::string, int> zhP;\n'
     '\t\t\t\tfor (ParticleSystem* zhS : TheParticleSystemManager->getAllParticleSystems()) { std::string n = zhS->getTemplate() ? zhS->getTemplate()->getName().str() : "?"; zhM[n]++; zhP[n] += zhS->getParticleCount(); }\n'
     '\t\t\t\tstd::string zn = std::string(getenv("ZH_TEST_PZAEHL")) + ".namen.txt"; FILE* zf = fopen(zn.c_str(), "w");\n'
     '\t\t\t\tif (zf) { for (auto& e : zhM) fprintf(zf, "%d\\t%d\\t%s\\n", e.second, zhP[e.first], e.first.c_str()); fclose(zf); }\n'
     '\t\t\t}\n'
     '\t\t\tfflush(zhF);\n'),
    ('#include "W3DDevice/GameClient/W3DParticleSys.h"\n', '#include "W3DDevice/GameClient/W3DParticleSys.h"\n#include <intrin.h>\n#include <map>\n#include <string>\nextern unsigned long long g_zhT[16]; // ZH-Test TEST-ONLY\n'),
])
print('eingespielt')

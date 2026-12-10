"""TEST ONLY (6g8): Copy_Back_Buffer_Scaled schreibt die ersten 10 Male Summen nach ZH_D3D11_LOG:
GammaPicture direkt gelesen, das verkleinerte Bild, und den Inhalt der Oberflaeche nach dem Schreiben.  python profdiag.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = '''    surface->unlock();
    return true;
}

bool Renderer::Supports_Texture_Format'''
assert s.count(a) == 1
b = '''    surface->unlock();
    { // ZH-TEST profdiag
        static int zn = 0;
        if (zn++ < 10)
        {
            std::vector<uint8_t> zg; Device->readTexture(GammaPicture.get(), 0, zg);
            unsigned long long sg = 0, sp = 0, ss = 0; for (uint8_t v : zg) sg += v; for (uint8_t v : pixels) sp += v;
            const render::LevelLock zl = surface->lock(nullptr, 0);
            if (zl.bits) { for (unsigned y = 0; y < surface->height(); ++y) for (unsigned x = 0; x < surface->width() * 4; ++x) ss += static_cast<uint8_t*>(zl.bits)[size_t(y) * zl.pitch + x]; surface->unlock(); }
            Backend_Log("profdiag %d: gamma %zu bytes sum %llu, scaled %zu bytes sum %llu, surface %ux%u pitch %u sum %llu", zn, zg.size(), sg, pixels.size(), sp,
                surface->width(), surface->height(), zl.pitch, ss);
        }
    }
    return true;
}

bool Renderer::Supports_Texture_Format'''
s = s.replace(a, b)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('profdiag eingespielt')

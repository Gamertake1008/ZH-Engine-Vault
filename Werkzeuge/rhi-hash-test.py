"""TEST ONLY, nie einchecken (Aufgabe 32): RHI-Protokoll je Bild. Mit ZH_RHI_HASH_LOG=<datei> schreibt
D3D11Device::present eine Zeile je Bild: laufende Nummer, Zahl der Zeichnungen, Zahl der Uploads und eine
FNV-1a-Pruefsumme ueber alle Uploads (Inhalt) und alle Zeichenargumente in ihrer Reihenfolge:
  - updateBuffer (Default-Puffer): Inhalt
  - gemappte Konstantenpuffer (WriteDiscard, immer ganz geschrieben): ganzer Inhalt beim Unmap
  - dynamische Vertex-/Indexpuffer: genau der gesperrte Bereich in BufferResource::unlock
  - updateTexture: nur Stufe, Pitch, Rechteck (Texturinhalte sind in 6g4 als gleich belegt)
Aufruf: python rhi-hash-test.py <engine>"""
import re
import sys

root = sys.argv[1]


def load(path):
    raw = open(path, 'rb').read().decode('utf-8')
    return raw.replace('\r\n', '\n'), '\r\n' in raw


def save(path, s, crlf):
    if crlf:
        s = s.replace('\n', '\r\n')
    open(path, 'wb').write(s.encode('utf-8'))


def rep(s, a, b):
    assert s.count(a) == 1, a
    return s.replace(a, b)


HELPER = r'''
// ZH-TEST Aufgabe 32 (rhi-hash-test.py)
#include <cstdio>
#include <cstdlib>
namespace {
struct ZhHash
{
    FILE * file = nullptr;
    bool checked = false;
    unsigned long long hash = 1469598103934665603ull;
    unsigned draws = 0, uploads = 0, frame = 0;
    void * mapPtr = nullptr;
    unsigned mapSize = 0;
    bool on()
    {
        if (!checked)
        {
            checked = true;
            const char * path = getenv("ZH_RHI_HASH_LOG");
            if (path && *path)
                file = fopen(path, "w");
        }
        return file != nullptr;
    }
    int detailFrom = -1, detailTo = -1;
    unsigned events = 0;
    void add(const void * data, size_t size)
    {
        const unsigned char * b = static_cast<const unsigned char *>(data);
        unsigned long long h = 1469598103934665603ull;
        for (size_t i = 0; i < size; ++i)
        {
            hash ^= b[i];
            hash *= 1099511628211ull;
            h ^= b[i];
            h *= 1099511628211ull;
        }
        if (detailFrom < 0)
        {
            const char * d = getenv("ZH_RHI_HASH_DETAIL"); // "von-bis" (Bildnummern des Protokolls)
            detailFrom = 0x7fffffff;
            if (d && *d)
                sscanf(d, "%d-%d", &detailFrom, &detailTo);
        }
        if (int(frame) >= detailFrom && int(frame) <= detailTo)
        {
            fprintf(file, "  %u.%u size %u %016llx", frame, events++, unsigned(size), h);
            if (size <= 64 * 4)
            {
                fprintf(file, " :");
                for (size_t i = 0; i + 4 <= size; i += 4)
                    fprintf(file, " %08x", *reinterpret_cast<const unsigned *>(b + i));
            }
            fprintf(file, "\n");
        }
    }
    template <class T> void addValue(const T & v) { add(&v, sizeof(v)); }
    void present()
    {
        if (!on())
            return;
        fprintf(file, "%u %u %u %016llx\n", frame, draws, uploads, hash);
        fflush(file);
        ++frame;
        events = 0;
        draws = uploads = 0;
        hash = 1469598103934665603ull;
    }
};
ZhHash g_zh;
}
void ZhHashAdd(const void * data, size_t size) { if (g_zh.on()) { ++g_zh.uploads; g_zh.addValue(7u); g_zh.add(data, size); } } // ZH-TEST
'''

# --- RHI D3D11Device.cpp ---
p = root + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
s, crlf = load(p)
last = list(re.finditer(r'^#include .*$', s, re.M))[-1]
s = s[:last.end()] + '\n' + HELPER + s[last.end():]
s = rep(s, '\tm_swapChain->Present(m_vsync ? 1 : 0, flags);',
        '\tg_zh.present(); // ZH-TEST\n\tm_swapChain->Present(m_vsync ? 1 : 0, flags);')
s = rep(s, '\tm_context->Draw(vertexCount, firstVertex);',
        '\tif (g_zh.on()) { ++g_zh.draws; g_zh.addValue(1u); g_zh.addValue(vertexCount); g_zh.addValue(firstVertex); } // ZH-TEST\n'
        '\tm_context->Draw(vertexCount, firstVertex);')
s = rep(s, '\tm_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);',
        '\tif (g_zh.on()) { ++g_zh.draws; g_zh.addValue(2u); g_zh.addValue(vertexCountPerInstance); g_zh.addValue(instanceCount); '
        'g_zh.addValue(firstVertex); g_zh.addValue(firstInstance); } // ZH-TEST\n'
        '\tm_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);')
s = rep(s, '\tm_context->DrawIndexed(indexCount, firstIndex, baseVertex);',
        '\tif (g_zh.on()) { ++g_zh.draws; g_zh.addValue(3u); g_zh.addValue(indexCount); g_zh.addValue(firstIndex); g_zh.addValue(baseVertex); } // ZH-TEST\n'
        '\tm_context->DrawIndexed(indexCount, firstIndex, baseVertex);')
s = rep(s, '\tif (FAILED(m_context->Map(b->get(), 0, d3dMode, 0, &mapped)))\n\t\treturn nullptr;',
        '\tif (FAILED(m_context->Map(b->get(), 0, d3dMode, 0, &mapped)))\n\t\treturn nullptr;\n'
        '\tif (g_zh.on()) { ++g_zh.uploads; g_zh.addValue(4u); g_zh.addValue(b->desc().sizeBytes); g_zh.addValue(unsigned(mode)); '
        'g_zh.mapPtr = hasFlag(b->desc().bind, BindFlags::ConstantBuffer) ? mapped.pData : nullptr; g_zh.mapSize = b->desc().sizeBytes; } // ZH-TEST')
s = rep(s, '\tif (auto* b = static_cast<D3D11Buffer*>(buffer))\n\t\tm_context->Unmap(b->get(), 0);',
        '\tif (g_zh.on() && g_zh.mapPtr) { g_zh.add(g_zh.mapPtr, g_zh.mapSize); g_zh.mapPtr = nullptr; } // ZH-TEST: constant buffers are written whole\n'
        '\tif (auto* b = static_cast<D3D11Buffer*>(buffer))\n\t\tm_context->Unmap(b->get(), 0);')
s = rep(s, '\tif (hasFlag(b->desc().bind, BindFlags::ConstantBuffer))\n\t{\n',
        '\tif (g_zh.on()) { ++g_zh.uploads; g_zh.addValue(5u); g_zh.addValue(offset); '
        'g_zh.add(data, hasFlag(b->desc().bind, BindFlags::ConstantBuffer) ? b->desc().sizeBytes : sizeBytes); } // ZH-TEST\n'
        '\tif (hasFlag(b->desc().bind, BindFlags::ConstantBuffer))\n\t{\n')
s = rep(s, '\tconst UINT subresource = D3D11CalcSubresource(mipLevel, 0, t->desc().mipLevels);\n\tif (rect)',
        '\tconst UINT subresource = D3D11CalcSubresource(mipLevel, 0, t->desc().mipLevels);\n'
        '\tif (g_zh.on()) { ++g_zh.uploads; g_zh.addValue(6u); g_zh.addValue(mipLevel); g_zh.addValue(pitch); '
        'if (rect) g_zh.add(rect, sizeof(*rect)); '
        '{ const bool bc = t->desc().format == Format::BC1_UNorm || t->desc().format == Format::BC2_UNorm || t->desc().format == Format::BC3_UNorm; '
        'unsigned h = rect ? unsigned(rect->bottom - rect->top) : (t->desc().height >> mipLevel); if (h == 0) h = 1; '
        'if (bc) h = (h + 3) / 4; g_zh.add(data, size_t(pitch) * h); } } // ZH-TEST: Inhalt\n\tif (rect)')
save(p, s, crlf)

# --- Render BufferResource.cpp: the bytes the game wrote into dynamic buffers ---
q = root + '/Core/Libraries/Source/Render/Source/BufferResource.cpp'
t, crlf = load(q)
t = rep(t, '\tctx.unmap(m_buffer.get());\n\treturn true;',
        '\tif (discard || noOverwrite) ZhHashAdd(m_mirror.data() + m_lockOffset, m_lockSize); '
        'else ZhHashAdd(m_mirror.data(), m_info.sizeBytes); // ZH-TEST\n'
        '\tctx.unmap(m_buffer.get());\n\treturn true;')
i = t.index('namespace render')
t = t[:i] + 'void ZhHashAdd(const void * data, size_t size); // ZH-TEST (RHI D3D11Device.cpp)\n\n' + t[i:]
save(q, t, crlf)
print('rhi-hash eingespielt (RHI + BufferResource)')

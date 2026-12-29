import struct
import zlib
from django.http import HttpResponse, JsonResponse


def manifest(request):
    data = {
        'name': 'Smart Department Management',
        'short_name': 'Smart Dept',
        'start_url': '/',
        'scope': '/',
        'display': 'standalone',
        'background_color': '#eef2f5',
        'theme_color': '#0b6e69',
        'icons': [
            {'src': '/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
            {'src': '/icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
        ],
    }
    return JsonResponse(data, content_type='application/manifest+json')


def icon(request, size):
    def chunk(tag, body):
        crc = zlib.crc32(tag + body) & 0xffffffff
        return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', crc)

    row = b'\x00' + bytes([11, 110, 105]) * size
    png = (b'\x89PNG\r\n\x1a\n'
           + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0))
           + chunk(b'IDAT', zlib.compress(row * size))
           + chunk(b'IEND', b''))
    return HttpResponse(png, content_type='image/png')


def service_worker(request):
    js = ("self.addEventListener('install', e => self.skipWaiting());\n"
          "self.addEventListener('fetch', e => {\n"
          "  e.respondWith(fetch(e.request).catch(() => new Response('You are offline.')));\n"
          "});")
    return HttpResponse(js, content_type='application/javascript')
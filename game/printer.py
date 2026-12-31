# -*- coding: utf-8 -*-
"""
Exportador e Impresora Wi-Fi para los dibujos de Itzel (`ExportadorImpresion`).

¿Cómo imprime una consola portátil R36 Ultra (ArkOS)?
1. Renderiza el dibujo en alta resolución listo para hoja carta (1200×1400 PNG)
   con encabezado personalizado ('Obra de Guadalupe Itzel Aragón Castillo · 5° B'),
   título, fecha y marco azul/negro, guardándolo en `<base_dir>/para_imprimir/`.
2. Si la consola tiene una impresora CUPS local (`lp`), envía el archivo directo.
3. Además enciende un mini servidor web Wi-Fi local (puerto 8085) con una página
   lista para imprimir con 1 toque desde el celular de mamá o papá (usando la
   impresora Wi-Fi de casa o guardando la imagen para imprimir).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
import re
import shutil
import socket
import subprocess
import threading
from typing import Dict, List, Optional, Tuple
import pygame

from config import COLOR_BY_ID, SCHOOL_NAME, STUDENT_GRADE, STUDENT_NAME


@dataclass
class ResultadoImpresion:
    """Resumen limpio de una exportación/impresión de dibujo."""

    png_path: str
    filename: str
    impreso_cups: bool
    wifi_url: str
    mensaje: str


class _SilentHandler(SimpleHTTPRequestHandler):
    """Manejador HTTP silencioso para no ensuciar el log de la R36 Ultra."""

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


class ExportadorImpresion:
    """Genera láminas imprimibles en alta calidad y expone galería Wi-Fi para imprimir."""

    WIFI_PORT = 8085

    def __init__(self, base_dir: str) -> None:
        self.base_dir = base_dir
        self.out_dir = os.path.join(base_dir, "para_imprimir")
        os.makedirs(self.out_dir, exist_ok=True)
        self._httpd: Optional[ThreadingHTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @staticmethod
    def _slug(texto: str) -> str:
        clean = re.sub(r"[^a-zA-Z0-9]+", "_", texto.lower()).strip("_")
        return clean or "dibujo"

    @staticmethod
    def obtener_ip_local() -> str:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(0.3)
            sock.connect(("8.8.8.8", 80))
            ip = sock.getsockname()[0]
            sock.close()
            return str(ip)
        except Exception:
            return "127.0.0.1"

    def iniciar_servidor_wifi(self) -> str:
        """Arranca el servidor HTTP local en segundo plano (idempotente)."""
        if self._httpd is None:
            try:
                handler = partial(_SilentHandler, directory=self.out_dir)
                self._httpd = ThreadingHTTPServer(("0.0.0.0", self.WIFI_PORT), handler)
                self._thread = threading.Thread(target=self._httpd.serve_forever, daemon=True)
                self._thread.start()
            except Exception:
                self._httpd = None
        ip = self.obtener_ip_local()
        return f"http://{ip}:{self.WIFI_PORT}/"

    def detener_servidor(self) -> None:
        if self._httpd is not None:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:
                pass
            self._httpd = None

    def _render_hoja_imprimible(
        self,
        grid: List[List[str]],
        titulo: str,
        fecha: str,
    ) -> pygame.Surface:
        """Crea una lámina vertical 1200×1320 nítida sobre papel blanco para imprimir."""
        W, H = 1200, 1320
        surf = pygame.Surface((W, H))
        surf.fill((255, 255, 255))

        # Marco decorativo Negro y Azul (los colores favoritos de Itzel)
        pygame.draw.rect(surf, (24, 30, 46), (26, 26, W - 52, H - 52), 8, border_radius=24)
        pygame.draw.rect(surf, (46, 138, 246), (42, 42, W - 84, H - 84), 4, border_radius=18)

        # Encabezado
        hdr = pygame.Rect(64, 66, W - 128, 132)
        pygame.draw.rect(surf, (238, 246, 255), hdr, border_radius=16)
        pygame.draw.rect(surf, (46, 138, 246), hdr, 3, border_radius=16)

        f_title = pygame.font.SysFont("DejaVu Sans", 42, bold=True)
        f_sub = pygame.font.SysFont("DejaVu Sans", 26, bold=True)
        f_meta = pygame.font.SysFont("DejaVu Sans", 22)

        t1 = f_title.render(f"Obra de Itzel: {titulo}", True, (24, 34, 58))
        t2 = f_sub.render(f"{STUDENT_NAME}  ·  {STUDENT_GRADE}  ·  {SCHOOL_NAME}", True, (36, 114, 242))
        t3 = f_meta.render(f"La Libreta Mágica de Itzel  ·  Fecha: {fecha}", True, (92, 106, 132))
        surf.blit(t1, (hdr.centerx - t1.get_width() // 2, hdr.y + 14))
        surf.blit(t2, (hdr.centerx - t2.get_width() // 2, hdr.y + 66))
        surf.blit(t3, (hdr.centerx - t3.get_width() // 2, hdr.y + 98))

        # Lienzo ampliado nítidamente (pixel-perfect)
        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 1
        max_w = W - 140
        max_h = H - 340
        cell = max(4, min(max_w // cols, max_h // rows))
        art_w = cols * cell
        art_h = rows * cell
        ox = (W - art_w) // 2
        oy = hdr.bottom + 36

        pygame.draw.rect(surf, (255, 255, 255), (ox - 6, oy - 6, art_w + 12, art_h + 12))
        pygame.draw.rect(surf, (32, 42, 66), (ox - 6, oy - 6, art_w + 12, art_h + 12), 4)

        for r in range(rows):
            ry = oy + r * cell
            for c in range(cols):
                cid = grid[r][c]
                rx = ox + c * cell
                if cid != ".":
                    col = COLOR_BY_ID.get(cid, (36, 114, 242))
                    pygame.draw.rect(surf, col, (rx, ry, cell, cell))

        # Pie de firma
        foot = f_sub.render("Hecho con cariño en mi R36 Ultra ★", True, (46, 138, 246))
        surf.blit(foot, (W // 2 - foot.get_width() // 2, H - 96))
        return surf

    def _actualizar_html_impresion(self, ultimo_png: str) -> None:
        pngs = sorted(
            [f for f in os.listdir(self.out_dir) if f.lower().endswith(".png")],
            reverse=True,
        )
        cards = []
        for fn in pngs[:24]:
            badge = " <span class='tag'>NUEVO</span>" if fn == ultimo_png else ""
            cards.append(
                f"<div class='card'>"
                f"<h3>{fn}{badge}</h3>"
                f"<img src='{fn}' alt='{fn}'/>"
                f"<div class='btns'>"
                f"<button onclick=\"imprimirImg('{fn}')\">Imprimir este dibujo</button>"
                f"<a class='dl' href='{fn}' download>Descargar PNG</a>"
                f"</div></div>"
            )
        html = f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Imprimir Dibujos de Itzel</title>
<style>
  body {{ font-family: system-ui, sans-serif; background:#0f1626; color:#eef5ff; margin:0; padding:18px; }}
  h1 {{ color:#52d2ff; text-align:center; margin-bottom:6px; }}
  p.sub {{ text-align:center; color:#b8cceb; margin-top:0; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:18px; max-width:1100px; margin:20px auto; }}
  .card {{ background:#182238; border:2px solid #2e8af6; border-radius:14px; padding:14px; text-align:center; }}
  .card img {{ width:100%; border-radius:10px; background:#fff; }}
  .btns {{ display:flex; gap:10px; justify-content:center; margin-top:12px; flex-wrap:wrap; }}
  button, a.dl {{ background:#2e8af6; color:#fff; border:none; padding:10px 16px; border-radius:10px; font-weight:700; text-decoration:none; cursor:pointer; font-size:15px; }}
  a.dl {{ background:#1e3a5f; border:1px solid #52d2ff; }}
  .tag {{ background:#38c87a; color:#081612; padding:2px 8px; border-radius:6px; font-size:12px; }}
  @media print {{ body {{ background:#fff; }} .noprint {{ display:none; }} }}
</style>
</head>
<body>
  <div class="noprint">
    <h1>Dibujos de Itzel — Listos para Imprimir</h1>
    <p class="sub">Toca <b>Imprimir este dibujo</b> desde tu celular o PC (conectados al mismo Wi-Fi que la R36 Ultra).</p>
  </div>
  <div class="grid">{''.join(cards)}</div>
  <script>
    function imprimirImg(src) {{
      const w = window.open('', '_blank');
      w.document.write('<html><body style="margin:0;text-align:center"><img src="' + src + '" style="max-width:100%;max-height:98vh" onload="window.print()"/></body></html>');
      w.document.close();
    }}
  </script>
</body>
</html>"""
        with open(os.path.join(self.out_dir, "index.html"), "w", encoding="utf-8") as fh:
            fh.write(html)

    def _intentar_lp(self, png_path: str) -> bool:
        lp_bin = shutil.which("lp")
        if not lp_bin:
            return False
        try:
            # Solo intenta si hay impresora predeterminada configurada en CUPS
            chk = subprocess.run(["lpstat", "-d"], capture_output=True, text=True, timeout=1.5)
            if chk.returncode != 0 or "no system default" in (chk.stdout + chk.stderr).lower():
                return False
            res = subprocess.run([lp_bin, png_path], capture_output=True, timeout=4.0)
            return res.returncode == 0
        except Exception:
            return False

    def exportar_e_imprimir(
        self,
        grid: List[List[str]],
        titulo: str,
        fecha: Optional[str] = None,
        iniciar_wifi: bool = True,
    ) -> ResultadoImpresion:
        """Exporta el dibujo a PNG imprimible, intenta CUPS y abre página Wi-Fi."""
        fecha_str = fecha or datetime.now().strftime("%Y-%m-%d %H:%M")
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        fn = f"itzel_{self._slug(titulo)}_{stamp}.png"
        png_path = os.path.join(self.out_dir, fn)

        surf = self._render_hoja_imprimible(grid, titulo, fecha_str)
        pygame.image.save(surf, png_path)
        self._actualizar_html_impresion(fn)

        impreso = self._intentar_lp(png_path)
        wifi_url = self.iniciar_servidor_wifi() if iniciar_wifi else ""

        if impreso:
            msg = f"¡Enviado a la impresora y guardado en para_imprimir/{fn}!"
        else:
            msg = f"Listo para imprimir en para_imprimir/{fn}"

        return ResultadoImpresion(
            png_path=png_path,
            filename=fn,
            impreso_cups=impreso,
            wifi_url=wifi_url,
            mensaje=msg,
        )

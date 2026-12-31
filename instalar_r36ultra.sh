#!/bin/bash
# ==============================================================================
# Instalador automático 1-clic de 'La Libreta Mágica de Itzel' para R36 Ultra (ArkOS)
# Detecta /roms2/ports o /roms/ports, instala el juego y deja listo Libreta_de_Itzel.sh
# ==============================================================================
set -e

REPO_URL="https://github.com/agustsirk/libreta-magica-itzel-r36.git"
TAR_URL="https://github.com/agustsirk/libreta-magica-itzel-r36/archive/refs/heads/main.tar.gz"

# Detectar carpeta de Ports en ArkOS (prioriza segunda microSD si existe /roms2/ports)
if [ -d "/roms2/ports" ]; then
    PORTS_DIR="/roms2/ports"
elif [ -d "/roms/ports" ]; then
    PORTS_DIR="/roms/ports"
else
    PORTS_DIR="$HOME/ports"
    mkdir -p "$PORTS_DIR"
fi

TARGET_DIR="$PORTS_DIR/libreta_itzel"
echo "====================================================="
echo "  Instalando La Libreta Mágica de Itzel en: $PORTS_DIR"
echo "====================================================="

# Preservar dibujos y sellos de Itzel si ya existía una instalación previa
SAVE_BAK=""
if [ -f "$TARGET_DIR/save_itzel.json" ]; then
    SAVE_BAK="/tmp/save_itzel_backup.json"
    cp "$TARGET_DIR/save_itzel.json" "$SAVE_BAK"
    echo "[0/3] Respaldando dibujos y progreso de Itzel..."
fi

SCRIPT_DIR=""
if [ -f "$0" ]; then
    SCRIPT_DIR="$(dirname "$(readlink -f "$0" 2>/dev/null || echo "$0")")"
fi
if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/main.py" ] && [ -f "$SCRIPT_DIR/Libreta_de_Itzel.sh" ]; then
    echo "[1/3] Copiando desde carpeta local..."
    rm -rf "$TARGET_DIR"
    mkdir -p "$TARGET_DIR"
    cp -r "$SCRIPT_DIR"/* "$TARGET_DIR"/
elif command -v git >/dev/null 2>&1; then
    if [ -d "$TARGET_DIR/.git" ]; then
        echo "[1/3] Actualizando repositorio existente..."
        if ! (git -c safe.directory='*' -C "$TARGET_DIR" fetch --depth 1 origin main && git -c safe.directory='*' -C "$TARGET_DIR" reset --hard origin/main); then
            rm -rf "$TARGET_DIR"
            git clone --depth 1 "$REPO_URL" "$TARGET_DIR"
        fi
    else
        echo "[1/3] Clonando desde GitHub..."
        rm -rf "$TARGET_DIR"
        git clone --depth 1 "$REPO_URL" "$TARGET_DIR"
    fi
else
    echo "[1/3] Descargando archivo desde GitHub (sin git)..."
    TMP_TAR="/tmp/libreta_itzel.tar.gz"
    TMP_DIR="/tmp/libreta_itzel_extract"
    rm -rf "$TMP_TAR" "$TMP_DIR" "$TARGET_DIR"
    curl -fSL "$TAR_URL" -o "$TMP_TAR"
    mkdir -p "$TMP_DIR"
    tar -xzf "$TMP_TAR" -C "$TMP_DIR"
    mv "$TMP_DIR"/libreta-magica-itzel-r36-* "$TARGET_DIR"
    rm -rf "$TMP_TAR" "$TMP_DIR"
fi

if [ -n "$SAVE_BAK" ] && [ -f "$SAVE_BAK" ]; then
    mv "$SAVE_BAK" "$TARGET_DIR/save_itzel.json"
    echo "      Progreso y dibujos de Itzel restaurados."
fi

echo "[2/3] Copiando lanzador Libreta_de_Itzel.sh..."
cp "$TARGET_DIR/Libreta_de_Itzel.sh" "$PORTS_DIR/Libreta_de_Itzel.sh"
chmod +x "$PORTS_DIR/Libreta_de_Itzel.sh" "$TARGET_DIR/Libreta_de_Itzel.sh" "$TARGET_DIR/main.py"

echo "[3/3] Verificando Python y Pygame..."
if python3 -c "import pygame" 2>/dev/null; then
    echo "OK: Python3 + Pygame listos."
else
    echo "AVISO: No se detectó pygame todavía. Instálalo con: sudo apt update && sudo apt install -y python3-pygame"
fi

echo ""
echo "¡LISTO! La Libreta Mágica de Itzel instalada en $PORTS_DIR"
echo "Reinicia EmulationStation (o entra directo a Ports -> Libreta_de_Itzel)."

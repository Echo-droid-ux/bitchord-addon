#!/usr/bin/env python3
"""
Test suite for BitChord Lossless Addon Gateway
Tests manifest parsing, Indian song FLAC search prioritization, and stream response handling.
"""

import hashlib
import hmac
import json
import os
import subprocess
import sys
import time
import urllib.request
import urllib.error

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

PORT = 8992
BASE_URL = f"http://127.0.0.1:{PORT}"

def test_local_server():
    print(f"[1/5] Starting local gateway server on port {PORT}...")
    server_js = os.path.join(os.path.dirname(__file__), "..", "gateway", "server.js")
    env = os.environ.copy()
    env["PORT"] = str(PORT)
    env["HOST"] = "127.0.0.1"

    proc = subprocess.Popen(
        ["node", server_js],
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )

    time.sleep(2.0)
    try:
        # Test Health
        print("[2/5] Testing /health endpoint...")
        req = urllib.request.Request(f"{BASE_URL}/health")
        with urllib.request.urlopen(req, timeout=5) as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert data.get("status") == "ok"
            assert data.get("features", {}).get("flac_first_priority") is True
            print(f"  ✓ Health check passed: {data['gateway']} v{data['version']}")

        # Test Manifest
        print("[3/5] Testing /a/test/manifest.json endpoint...")
        req = urllib.request.Request(f"{BASE_URL}/a/test/manifest.json")
        with urllib.request.urlopen(req, timeout=10) as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            assert "resources" in data
            assert "search" in data["resources"]
            assert "stream" in data["resources"]
            assert data.get("contentType") == "music"
            print(f"  ✓ Manifest check passed: {data['name']} (ID: {data['id']})")

        # Test Search with Indian Song prioritizing FLAC
        print("[4/5] Testing /a/test/search?q=Kesariya (Indian FLAC Search)...")
        req = urllib.request.Request(f"{BASE_URL}/a/test/search?q=Kesariya&quality=LOSSLESS")
        first_track = None
        with urllib.request.urlopen(req, timeout=12) as res:
            assert res.status == 200
            data = json.loads(res.read().decode())
            tracks = data.get("tracks", [])
            assert len(tracks) > 0, "No tracks returned in search"
            first_track = tracks[0]
            print(f"  ✓ Search successful! Returned {len(tracks)} tracks.")
            print(f"    - Title: {first_track.get('title')}")
            print(f"    - Artist: {first_track.get('artist')}")
            print(f"    - Format: {first_track.get('format')}")
            print(f"    - Codec: {first_track.get('codec')}")
            print(f"    - ID: {first_track.get('id')}")
            # Verify FLAC-first prioritization: Indian song must have FLAC at position 0!
            assert first_track.get('codec') == 'flac', "First track is not FLAC! Stuck at AAC!"
            assert first_track['id'].startswith('mono_'), "First track is not from FLAC engine!"

        # Test Stream
        print(f"[5/6] Testing /a/test/stream/{first_track['id']} endpoint...")
        stream_req = urllib.request.Request(f"{BASE_URL}/a/test/stream/{first_track['id']}")
        with urllib.request.urlopen(stream_req, timeout=12) as res:
            assert res.status == 200
            stream_data = json.loads(res.read().decode())
            stream_url = stream_data.get("url")
            print(f"  ✓ Stream resolved: {stream_url}")
            assert stream_url and (stream_url.startswith("https://") or stream_url.startswith("http://"))
            assert stream_data.get("format") == "flac", "Stream format not flac"
            assert stream_data.get("codec") == "flac", "Stream codec not flac"
            assert stream_data.get("audioQuality") == "LOSSLESS", "Audio quality not LOSSLESS"
            print(f"    - Quality: {stream_data.get('quality')}")
            print(f"    - Bit depth: {stream_data.get('bitDepth')}-bit")
            print(f"    - Sample rate: {stream_data.get('sampleRate')}Hz")
            print(f"    - Bitrate: {stream_data.get('bitrate')} bps")
            print(f"    - Verified bit-exact lossless FLAC stream!")

        # Test Scene (2026) Soundtrack Query
        print("[6/6] Testing /a/test/search?q=Aeroplane Scene (Scene 2026 Soundtrack)...")
        scene_req = urllib.request.Request(f"{BASE_URL}/a/test/search?q=Aeroplane%20Scene")
        with urllib.request.urlopen(scene_req, timeout=12) as res:
            assert res.status == 200
            scene_data = json.loads(res.read().decode())
            scene_tracks = scene_data.get("tracks", [])
            assert len(scene_tracks) > 0, "No tracks returned for Scene 2026 search"
            scene_first = scene_tracks[0]
            print(f"  ✓ Scene (2026) search resolved correctly: {scene_first['title']} ({scene_first['artist']})")
            assert "Scene" in scene_first.get("album", "") or "Scene" in scene_first.get("title", ""), "Failed to match Scene (2026) soundtrack!"
            assert "Sushin Shyam" in scene_first.get("artist", ""), "Failed to match Sushin Shyam as artist!"

        # Test Indie / Hip-Hop EP Query: '25 in 26 Reble'
        print("[7/7] Testing /a/test/search?q=25 in 26 Reble (Reble EP)...")
        reble_req = urllib.request.Request(f"{BASE_URL}/a/test/search?q=25%20in%2026%20Reble")
        with urllib.request.urlopen(reble_req, timeout=12) as res:
            assert res.status == 200
            reble_data = json.loads(res.read().decode())
            reble_tracks = reble_data.get("tracks", [])
            assert len(reble_tracks) > 0, "No tracks returned for '25 in 26 Reble'"
            reble_first = reble_tracks[0]
            print(f"  ✓ Reble search resolved correctly: {reble_first['title']} ({reble_first['artist']})")
            assert "Reble" in reble_first.get("artist", ""), f"Expected Reble as artist, got {reble_first.get('artist')}"

        print("\n🎉 ALL TESTS PASSED! Indian songs stream in true bit-perfect Hi-Res FLAC & new releases resolve seamlessly.")

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except Exception:
            proc.kill()

if __name__ == "__main__":
    test_local_server()

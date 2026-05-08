#!/usr/bin/env python3
import argparse
import base64
import json
import sys
from pathlib import Path
from typing import Any, Dict

import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DEFAULT_APP_ID = "zF5kkNsCvckX4aIpRdHxpFkcSMxnGZky"
DEFAULT_CONFIG_PATH = Path("/root/.config/bdpan/config.json")
DEFAULT_TOKEN_KEY_PATH = Path("/root/.config/bdpan/.token_key")


def decrypt_token(config_path: Path = DEFAULT_CONFIG_PATH, token_key_path: Path = DEFAULT_TOKEN_KEY_PATH) -> str:
    cfg = json.loads(config_path.read_text())
    key = bytes.fromhex(token_key_path.read_text().strip())
    payload = cfg["auth"]["access_token"].split(":", 2)[2]
    raw = base64.b64decode(payload)
    token = AESGCM(key).decrypt(raw[:12], raw[12:], None).decode()
    return token


def http_get(url: str, params: Dict[str, Any]) -> Dict[str, Any]:
    resp = requests.get(url, params=params, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    resp.raise_for_status()
    return resp.json()


def http_post(url: str, params: Dict[str, Any], data: Dict[str, Any]) -> Dict[str, Any]:
    resp = requests.post(url, params=params, data=data, headers={"User-Agent": "Mozilla/5.0"}, timeout=30)
    resp.raise_for_status()
    return resp.json()


def do_share_verify(access_token: str, short_url: str, pwd: str, appid: str) -> Dict[str, Any]:
    url = "https://pan.baidu.com/apaas/1.0/share/verify"
    params = {
        "product": "netdisk",
        "appid": appid,
        "access_token": access_token,
        "short_url": short_url,
    }
    return http_post(url, params, {"pwd": pwd})


def do_share_list(access_token: str, short_url: str, **extra: Any) -> Dict[str, Any]:
    url = "https://pan.baidu.com/apaas/1.0/share/list"
    params = {
        "product": "netdisk",
        "access_token": access_token,
        "short_url": short_url,
    }
    params.update({k: v for k, v in extra.items() if v is not None})
    return http_get(url, params)


def do_xpan_listall(access_token: str, path: str) -> Dict[str, Any]:
    url = "https://pan.baidu.com/rest/2.0/xpan/file"
    params = {
        "method": "listall",
        "openapi": "xpansdk",
        "access_token": access_token,
        "path": path,
        "recursion": 1,
        "limit": 100,
        "web": 1,
    }
    return http_get(url, params)


def do_xpan_multimedia(access_token: str, path: str | None = None, fsids: str | None = None, dlink: int = 1) -> Dict[str, Any]:
    url = "https://pan.baidu.com/rest/2.0/xpan/multimedia"
    params: Dict[str, Any] = {
        "method": "filemetas",
        "openapi": "xpansdk",
        "access_token": access_token,
        "dlink": dlink,
        "thumb": 1,
        "extra": 1,
        "needmedia": 1,
    }
    if path is not None:
        params["path"] = path
    if fsids is not None:
        params["fsids"] = fsids
    return http_get(url, params)


def main() -> int:
    parser = argparse.ArgumentParser(description="Probe Baidu apaas/xpan APIs using the local bdpan login state")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("token")
    p.add_argument("--reveal", action="store_true", help="Print full token (unsafe; default is prefix only)")

    p = sub.add_parser("share-verify")
    p.add_argument("--short-url", required=True)
    p.add_argument("--pwd", required=True)
    p.add_argument("--appid", default=DEFAULT_APP_ID)

    p = sub.add_parser("share-list")
    p.add_argument("--short-url", required=True)
    p.add_argument("--path")
    p.add_argument("--dir")
    p.add_argument("--folder")
    p.add_argument("--guid")
    p.add_argument("--fsid")

    p = sub.add_parser("xpan-listall")
    p.add_argument("--path", required=True)

    p = sub.add_parser("xpan-multimedia")
    p.add_argument("--path")
    p.add_argument("--fsids")

    args = parser.parse_args()
    token = decrypt_token()

    if args.cmd == "token":
        if args.reveal:
            result = {"access_token": token}
        else:
            result = {"access_token_prefix": token[:12], "length": len(token)}
    elif args.cmd == "share-verify":
        result = do_share_verify(token, args.short_url, args.pwd, args.appid)
    elif args.cmd == "share-list":
        result = do_share_list(token, args.short_url, path=args.path, dir=args.dir, folder=args.folder, guid=args.guid, fsid=args.fsid)
    elif args.cmd == "xpan-listall":
        result = do_xpan_listall(token, args.path)
    elif args.cmd == "xpan-multimedia":
        result = do_xpan_multimedia(token, path=args.path, fsids=args.fsids)
    else:
        raise SystemExit(2)

    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

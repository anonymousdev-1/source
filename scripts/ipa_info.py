"""Read what an AltStore / SideStore / LiveContainer source needs from an .ipa:
bundle ID, version, build, minimum iOS, privacy strings and entitlements
(main app + extensions), using only the Python standard library."""
import io
import plistlib
import re
import struct
import zipfile

LC_CODE_SIGNATURE = 0x1D
CSMAGIC_EMBEDDED_SIGNATURE = 0xFADE0CC0
CSMAGIC_EMBEDDED_ENTITLEMENTS = 0xFADE7171

# Entitlements AltStore/SideStore add or manage themselves: never listed in a source.
IGNORED_ENTITLEMENTS = {
    "application-identifier",
    "com.apple.developer.team-identifier",
    "keychain-access-groups",
    "get-task-allow",
    "com.apple.security.application-groups",
}


def _slices(data):
    magic = struct.unpack(">I", data[:4])[0]
    if magic in (0xCAFEBABE, 0xCAFEBABF):  # fat binary
        n = struct.unpack(">I", data[4:8])[0]
        is64 = magic == 0xCAFEBABF
        size = 32 if is64 else 20
        for i in range(n):
            e = data[8 + i * size: 8 + (i + 1) * size]
            if is64:
                _, _, off, sz, _ = struct.unpack(">iiQQI", e[:28])
            else:
                _, _, off, sz, _ = struct.unpack(">iiIII", e)
            yield data[off: off + sz]
    else:
        yield data


def macho_entitlements(data):
    for sl in _slices(data):
        magic = struct.unpack("<I", sl[:4])[0]
        if magic not in (0xFEEDFACF, 0xFEEDFACE):
            continue
        hdr = 32 if magic == 0xFEEDFACF else 28
        ncmds = struct.unpack("<I", sl[16:20])[0]
        p = hdr
        for _ in range(ncmds):
            cmd, size = struct.unpack("<II", sl[p: p + 8])
            if cmd == LC_CODE_SIGNATURE:
                off, sz = struct.unpack("<II", sl[p + 8: p + 16])
                blob = sl[off: off + sz]
                if struct.unpack(">I", blob[:4])[0] != CSMAGIC_EMBEDDED_SIGNATURE:
                    return {}
                count = struct.unpack(">I", blob[8:12])[0]
                for i in range(count):
                    _, boff = struct.unpack(">II", blob[12 + i * 8: 20 + i * 8])
                    bmagic, blen = struct.unpack(">II", blob[boff: boff + 8])
                    if bmagic == CSMAGIC_EMBEDDED_ENTITLEMENTS:
                        return plistlib.loads(blob[boff + 8: boff + blen])
                return {}
            p += size
    return {}


def ipa_info(ipa_bytes):
    z = zipfile.ZipFile(io.BytesIO(ipa_bytes))
    names = z.namelist()
    app = next(n for n in names if re.fullmatch(r"Payload/[^/]+\.app/Info\.plist", n))
    root = app[: -len("Info.plist")]
    info = plistlib.loads(z.read(app))
    privacy, ents = {}, {}
    bundles = [root] + sorted({n[: n.index(".appex/") + 7] for n in names
                               if n.startswith(root + "PlugIns/") and ".appex/" in n})
    for b in bundles:
        try:
            pl = plistlib.loads(z.read(b + "Info.plist"))
        except KeyError:
            continue
        for k, v in pl.items():
            if k.startswith("NS") and k.endswith("UsageDescription") and isinstance(v, str):
                privacy.setdefault(k, v)
        exe = pl.get("CFBundleExecutable")
        if exe and (b + exe) in names:
            for k, v in macho_entitlements(z.read(b + exe)).items():
                if v not in (False, None, [], ""):
                    ents[k] = v
    return {
        "bundleIdentifier": info["CFBundleIdentifier"],
        "version": str(info.get("CFBundleShortVersionString", "")),
        "buildVersion": str(info.get("CFBundleVersion", "")),
        "minOSVersion": str(info.get("MinimumOSVersion", "15.0")),
        "privacy": dict(sorted(privacy.items())),
        "entitlements": sorted(ents),
    }


if __name__ == "__main__":
    import json
    import sys
    for f in sys.argv[1:]:
        print(f, json.dumps(ipa_info(open(f, "rb").read()), indent=1, ensure_ascii=False))

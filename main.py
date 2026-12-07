"""One-line TOTP: a complete RFC 6238 authenticator in a single line of Python.

Running this file prints the one-line entry, proves it is valid Python, and
checks the exact algorithm it implements against the six published test
vectors from RFC 6238 Appendix B (SHA-1, secret "12345678901234567890").

The one line itself, run on its own (python3 -c "<the line>"), prints the
current 6-digit TOTP code for the demo secret JBSWY3DPEHPK3PXP -- the same
code a TOTP authenticator app shows for that secret, changing every 30 s.
"""

ONE_LINE = "import time,hmac,hashlib,base64,struct;print(f\"{(lambda h:(lambda o:(int.from_bytes(h[o:o+4],'big')&0x7fffffff)%10**6)(h[-1]&15))(hmac.new(base64.b32decode('JBSWY3DPEHPK3PXP'),struct.pack('>Q',int(time.time())//30),hashlib.sha1).digest()):06d}\")"

# RFC 6238 Appendix B test vectors (SHA-1, ASCII secret "12345678901234567890",
# base32 "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"): (unix time, expected 8-digit code).
VECTORS = [
    (59, "94287082"),
    (1111111109, "07081804"),
    (1111111111, "14050471"),
    (1234567890, "89005924"),
    (2000000000, "69279037"),
    (20000000000, "65353130"),
]


def totp(secret_b32, unix_time, digits=8):
    """The one-liner's algorithm, spelled out so the vectors can be checked."""
    import base64
    import hashlib
    import hmac
    import struct

    digest = hmac.new(
        base64.b32decode(secret_b32),
        struct.pack(">Q", unix_time // 30),
        hashlib.sha1,
    ).digest()
    offset = digest[-1] & 15
    code = (int.from_bytes(digest[offset:offset + 4], "big") & 0x7FFFFFFF) % 10**digits
    return f"{code:0{digits}d}"


def main():
    print("ONE-LINE TOTP  (RFC 6238, 245 characters)")
    print()
    print(ONE_LINE)
    print()
    compile(ONE_LINE, "<one-line-totp>", "exec")  # the line is valid Python
    print("syntax: OK -- the line above runs as written (python3 -c \"<line>\")")
    print()
    print("RFC 6238 Appendix B test vectors (fixed inputs, deterministic):")
    secret = "GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ"
    passed = 0
    for unix_time, expected in VECTORS:
        got = totp(secret, unix_time)
        status = "OK" if got == expected else "FAIL"
        passed += got == expected
        print(f"  t={unix_time:<11} -> {got}  (expected {expected})  {status}")
    print()
    print(f"vectors: {passed}/{len(VECTORS)} pass")
    print()
    print("live cross-check (demo secret JBSWY3DPEHPK3PXP, current 30 s window):")
    import subprocess
    import time

    now = int(time.time())
    expected = totp("JBSWY3DPEHPK3PXP", now, digits=6)
    try:
        live = subprocess.run(
            ["python3", "-c", ONE_LINE],
            capture_output=True, text=True, timeout=10,
        ).stdout.strip()
    except Exception:
        live = ""
    print(f"live cross-check: {'MATCH' if live == expected else 'MISMATCH'}")


if __name__ == "__main__":
    main()

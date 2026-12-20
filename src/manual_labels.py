"""Hand labels from reading each of the 267 low-rated onboarding reviews (Claude, 20 Dec 2026).
Codes: O=signup/OTP/mobile, P=PAN/name mismatch, A=Aadhaar/DigiLocker, S=selfie/camera/liveness,
B=bank/penny-drop, E=e-sign fails, W=waiting for approval/activation, L=KYC done but app keeps asking (status sync),
X=process friction (forced KYC before browsing, offline documents), U=KYC failed, step not stated, N=not a new-user onboarding complaint."""
L = """O:3,21,22,23,65,72,107,113,123,149,177,190,230,254,258
P:16,24,33,59,70,73,142,171,217,222
A:5,14,44,193,215
S:29,81,83,88,91,92,96,97,102,109,110,137,141,153,184,211,263
B:53,56,119,182,199,206,212
E:0,15,63,76,178,228
W:7,25,27,32,38,40,46,57,64,67,80,87,89,93,98,103,104,111,115,125,131,140,146,151,162,164,165,174,176,181,186,191,192,226,234,239,240,244,246,248,255,256,261,266
L:41,86,126,163,167,180,201,229,257
X:1,18,19,30,54,77,108,132,241
U:4,17,42,45,49,52,66,84,85,90,95,105,112,120,121,127,128,130,133,138,150,154,158,170,224,225,231,233,235,238,245,251,262,265"""
SUPPORT = [0,17,27,32,38,46,49,52,53,56,57,65,67,70,80,84,86,90,93,95,103,111,115,140,154,174,176,182,231,244,245,256]
LABELS = {int(i): code for line in L.splitlines() for code, ids in [line.split(":")] for i in ids.split(",")}

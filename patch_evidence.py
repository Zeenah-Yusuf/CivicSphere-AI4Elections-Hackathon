"""Adds photo evidence to reports and rumours (CivicSphere NG, 9 Dec 2026).
Run from the backend folder:  python patch_evidence.py   (safe to run twice)
Then:  pip install Pillow  and  python -m scripts.add_evidence_table"""
import base64
import sys
from pathlib import Path

NEW = {
 "app/services/evidence_service.py": "IiIiUGhvdG8gZXZpZGVuY2UgZm9yIHJlcG9ydHMgYW5kIHJ1bW91cnMuCgpQcml2YWN5IHJ1bGVzIChQcmVjaW91cywgREVDLTA0IGFuZCBERUMtMDYpOgotIEV2ZXJ5IHBob3RvIGlzIGRlY29kZWQgYW5kIHJlZHJhd24gb250byBhIGJsYW5rIGltYWdlLCBzbyBFWElGLCBHUFMgbG9jYXRpb24sIGNhbWVyYSBtb2RlbCwKICBYTVAgYW5kIG90aGVyIG1ldGFkYXRhIGFyZSByZW1vdmVkLiBPcmllbnRhdGlvbiBpcyBhcHBsaWVkIGZpcnN0IHNvIHRoZSBwaG90byBzdGF5cyB1cHJpZ2h0LgotIFBob3RvcyBhcmUgcmVzaXplZCB0byBhdCBtb3N0IDE2MDAgcHggYW5kIHNhdmVkIGFzIEpQRUcuIEFueXRoaW5nIHRoYXQgaXMgbm90IGEgcmVhbCBpbWFnZSBpcyByZWZ1c2VkLgotIEZpbGVzIGFyZSBrZXB0IGluIGEgcHJpdmF0ZSBmb2xkZXIgdGhhdCBpcyBOT1Qgc2VydmVkIHB1YmxpY2x5LiBPbmx5IHJldmlld2VycyBjYW4gb3BlbiB0aGVtLCB3aXRoIHRoZSByZXZpZXdlciBrZXkuCi0gV2hlbiBhIHJlcG9ydGVyIGRlbGV0ZXMgdGhlaXIgcmVwb3J0IHdpdGggdGhlIGRlbGV0ZSBjb2RlLCBpdHMgcGhvdG9zIGFyZSBkZWxldGVkIHRvby4iIiIKaW1wb3J0IGlvCmltcG9ydCB1dWlkCmZyb20gcGF0aGxpYiBpbXBvcnQgUGF0aAoKZnJvbSBQSUwgaW1wb3J0IEltYWdlLCBJbWFnZU9wcywgVW5pZGVudGlmaWVkSW1hZ2VFcnJvcgpmcm9tIHNxbGFsY2hlbXkgaW1wb3J0IGRlbGV0ZSwgZnVuYywgc2VsZWN0CmZyb20gc3FsYWxjaGVteS5leHQuYXN5bmNpbyBpbXBvcnQgQXN5bmNTZXNzaW9uCgpmcm9tIGFwcC5jb3JlLmNvbmZpZyBpbXBvcnQgc2V0dGluZ3MKZnJvbSBhcHAubW9kZWxzIGltcG9ydCBFdmlkZW5jZVBob3RvCgpJbWFnZS5NQVhfSU1BR0VfUElYRUxTID0gNDBfMDAwXzAwMCAgIyByZWZ1c2UgZGVjb21wcmVzc2lvbiBib21icwpBTExPV0VEID0geyJKUEVHIiwgIlBORyIsICJXRUJQIiwgIk1QTyJ9Ck1BWF9TSURFID0gMTYwMAoKCmRlZiBmb2xkZXIoKSAtPiBQYXRoOgogICAgcCA9IFBhdGgoc2V0dGluZ3MuRVZJREVOQ0VfRElSKQogICAgcC5ta2RpcihwYXJlbnRzPVRydWUsIGV4aXN0X29rPVRydWUsIG1vZGU9MG83MDApCiAgICByZXR1cm4gcAoKCmRlZiBjbGVhbl9pbWFnZShkYXRhOiBieXRlcykgLT4gdHVwbGVbYnl0ZXMsIGludCwgaW50XToKICAgICIiIlJldHVybnMgKGpwZWdfYnl0ZXMsIHdpZHRoLCBoZWlnaHQpIHdpdGggYWxsIG1ldGFkYXRhIHJlbW92ZWQuIFJhaXNlcyBWYWx1ZUVycm9yIGZvciBhbnl0aGluZyBlbHNlLiIiIgogICAgdHJ5OgogICAgICAgIHdpdGggSW1hZ2Uub3Blbihpby5CeXRlc0lPKGRhdGEpKSBhcyBwcm9iZToKICAgICAgICAgICAgZm10ID0gcHJvYmUuZm9ybWF0CiAgICAgICAgICAgIHByb2JlLnZlcmlmeSgpCiAgICAgICAgaWYgZm10IG5vdCBpbiBBTExPV0VEOgogICAgICAgICAgICByYWlzZSBWYWx1ZUVycm9yKCJ1bnN1cHBvcnRlZF9pbWFnZV90eXBlIikKICAgICAgICB3aXRoIEltYWdlLm9wZW4oaW8uQnl0ZXNJTyhkYXRhKSkgYXMgaW06CiAgICAgICAgICAgIGltID0gSW1hZ2VPcHMuZXhpZl90cmFuc3Bvc2UoaW0pCiAgICAgICAgICAgIGltID0gaW0uY29udmVydCgiUkdCIikKICAgICAgICAgICAgaW0udGh1bWJuYWlsKChNQVhfU0lERSwgTUFYX1NJREUpKQogICAgICAgICAgICBjbGVhbiA9IEltYWdlLm5ldygiUkdCIiwgaW0uc2l6ZSkgICMgYSBmcmVzaCBpbWFnZSBjYXJyaWVzIG5vIEVYSUYsIEdQUywgWE1QIG9yIElDQyBkYXRhCiAgICAgICAgICAgIGNsZWFuLnBhc3RlKGltKQogICAgICAgIG91dCA9IGlvLkJ5dGVzSU8oKQogICAgICAgIGNsZWFuLnNhdmUob3V0LCAiSlBFRyIsIHF1YWxpdHk9ODIsIG9wdGltaXplPVRydWUpCiAgICAgICAgcmV0dXJuIG91dC5nZXR2YWx1ZSgpLCBjbGVhbi53aWR0aCwgY2xlYW4uaGVpZ2h0CiAgICBleGNlcHQgVmFsdWVFcnJvcjoKICAgICAgICByYWlzZQogICAgZXhjZXB0IChVbmlkZW50aWZpZWRJbWFnZUVycm9yLCBJbWFnZS5EZWNvbXByZXNzaW9uQm9tYkVycm9yLCBPU0Vycm9yLCBTeW50YXhFcnJvcik6CiAgICAgICAgcmFpc2UgVmFsdWVFcnJvcigibm90X2FuX2ltYWdlIikKCgphc3luYyBkZWYgY291bnQoZGI6IEFzeW5jU2Vzc2lvbiwgcmV2aWV3X2l0ZW1faWQ6IGludCkgLT4gaW50OgogICAgcmV0dXJuIChhd2FpdCBkYi5leGVjdXRlKHNlbGVjdChmdW5jLmNvdW50KCkpLnNlbGVjdF9mcm9tKEV2aWRlbmNlUGhvdG8pCiAgICAgICAgICAgICAgICAgICAgICAgICAgICAgLndoZXJlKEV2aWRlbmNlUGhvdG8ucmV2aWV3X2l0ZW1faWQgPT0gcmV2aWV3X2l0ZW1faWQpKSkuc2NhbGFyX29uZSgpCgoKYXN5bmMgZGVmIHN0b3JlKGRiOiBBc3luY1Nlc3Npb24sIG1vZHVsZTogc3RyLCByZWZfaWQ6IHN0ciwgcmV2aWV3X2l0ZW1faWQ6IGludCwganBlZzogYnl0ZXMsIHc6IGludCwgaDogaW50KSAtPiBzdHI6CiAgICBwaG90b19pZCA9IHV1aWQudXVpZDQoKS5oZXgKICAgIHBhdGggPSBmb2xkZXIoKSAvIGYie3Bob3RvX2lkfS5qcGciCiAgICBwYXRoLndyaXRlX2J5dGVzKGpwZWcpCiAgICBwYXRoLmNobW9kKDBvNjAwKQogICAgZGIuYWRkKEV2aWRlbmNlUGhvdG8ocGhvdG9faWQ9cGhvdG9faWQsIG1vZHVsZT1tb2R1bGUsIHJlZl9pZD1yZWZfaWQsIHJldmlld19pdGVtX2lkPXJldmlld19pdGVtX2lkLAogICAgICAgICAgICAgICAgICAgICAgICAgc2l6ZV9ieXRlcz1sZW4oanBlZyksIHdpZHRoPXcsIGhlaWdodD1oKSkKICAgIGF3YWl0IGRiLmZsdXNoKCkKICAgIHJldHVybiBwaG90b19pZAoKCmFzeW5jIGRlZiBkZWxldGVfZm9yKGRiOiBBc3luY1Nlc3Npb24sIG1vZHVsZTogc3RyLCByZWZfaWQ6IHN0cikgLT4gaW50OgogICAgcm93cyA9IChhd2FpdCBkYi5leGVjdXRlKHNlbGVjdChFdmlkZW5jZVBob3RvLnBob3RvX2lkKS53aGVyZSgKICAgICAgICBFdmlkZW5jZVBob3RvLm1vZHVsZSA9PSBtb2R1bGUsIEV2aWRlbmNlUGhvdG8ucmVmX2lkID09IHJlZl9pZCkpKS5zY2FsYXJzKCkuYWxsKCkKICAgIGZvciBwaWQgaW4gcm93czoKICAgICAgICAoZm9sZGVyKCkgLyBmIntwaWR9LmpwZyIpLnVubGluayhtaXNzaW5nX29rPVRydWUpCiAgICBhd2FpdCBkYi5leGVjdXRlKGRlbGV0ZShFdmlkZW5jZVBob3RvKS53aGVyZShFdmlkZW5jZVBob3RvLm1vZHVsZSA9PSBtb2R1bGUsIEV2aWRlbmNlUGhvdG8ucmVmX2lkID09IHJlZl9pZCkpCiAgICByZXR1cm4gbGVuKHJvd3MpCg==",
 "app/api/v1/endpoints/evidence.py": "IiIiUGhvdG8gZXZpZGVuY2U6IHVwbG9hZCBieSB0aGUgcmVwb3J0ZXIsIHZpZXdpbmcgYnkgcmV2aWV3ZXJzIG9ubHkuIiIiCmltcG9ydCBhc3luY2lvCmltcG9ydCByZQoKZnJvbSBmYXN0YXBpIGltcG9ydCBBUElSb3V0ZXIsIERlcGVuZHMsIEZpbGUsIEZvcm0sIEhUVFBFeGNlcHRpb24sIFVwbG9hZEZpbGUKZnJvbSBmYXN0YXBpLnJlc3BvbnNlcyBpbXBvcnQgRmlsZVJlc3BvbnNlCmZyb20gc3FsYWxjaGVteSBpbXBvcnQgc2VsZWN0CmZyb20gc3FsYWxjaGVteS5leHQuYXN5bmNpbyBpbXBvcnQgQXN5bmNTZXNzaW9uCgpmcm9tIGFwcC5jb3JlIGltcG9ydCBhdWRpdApmcm9tIGFwcC5jb3JlLmNvbmZpZyBpbXBvcnQgc2V0dGluZ3MKZnJvbSBhcHAuY29yZS5wcml2YWN5IGltcG9ydCBkZWxldGVfY29kZSwgdmVyaWZ5X2RlbGV0ZV9jb2RlCmZyb20gYXBwLmNvcmUuc2VjdXJpdHkgaW1wb3J0IHJlcXVpcmVfYWRtaW4KZnJvbSBhcHAuZGVwZW5kZW5jaWVzLmRhdGFiYXNlIGltcG9ydCBnZXRfZGIKZnJvbSBhcHAubW9kZWxzIGltcG9ydCBFdmlkZW5jZVBob3RvLCBSZXBvcnQsIFJldmlld0l0ZW0KZnJvbSBhcHAuc2VydmljZXMgaW1wb3J0IGV2aWRlbmNlX3NlcnZpY2UgYXMgZXYKCnJvdXRlciA9IEFQSVJvdXRlcigpCk5PVEUgPSAiTG9jYXRpb24gYW5kIGNhbWVyYSBkZXRhaWxzIHdlcmUgcmVtb3ZlZCBmcm9tIHRoZSBwaG90by4gT25seSByZXZpZXdlcnMgY2FuIHNlZSBpdC4iCgoKZGVmIGNsYWltX3VwbG9hZF90b2tlbihyZXZpZXdfaXRlbV9pZDogaW50KSAtPiBzdHI6CiAgICByZXR1cm4gZGVsZXRlX2NvZGUoZiJjbGFpbS17cmV2aWV3X2l0ZW1faWR9IikKCgphc3luYyBkZWYgX3JlYWQocGhvdG86IFVwbG9hZEZpbGUpIC0+IHR1cGxlW2J5dGVzLCBpbnQsIGludF06CiAgICBkYXRhID0gYXdhaXQgcGhvdG8ucmVhZChzZXR0aW5ncy5NQVhfUEhPVE9fQllURVMgKyAxKQogICAgaWYgbGVuKGRhdGEpID4gc2V0dGluZ3MuTUFYX1BIT1RPX0JZVEVTOgogICAgICAgIHJhaXNlIEhUVFBFeGNlcHRpb24oNDEzLCAicGhvdG9fdG9vX2xhcmdlIikKICAgIHRyeToKICAgICAgICByZXR1cm4gYXdhaXQgYXN5bmNpby50b190aHJlYWQoZXYuY2xlYW5faW1hZ2UsIGRhdGEpCiAgICBleGNlcHQgVmFsdWVFcnJvciBhcyBlOgogICAgICAgIHJhaXNlIEhUVFBFeGNlcHRpb24oNDIyLCBzdHIoZSkpCgoKYXN5bmMgZGVmIF9zYXZlKGRiLCBtb2R1bGU6IHN0ciwgcmVmX2lkOiBzdHIsIGl0ZW1faWQ6IGludCwgcGhvdG86IFVwbG9hZEZpbGUpIC0+IGRpY3Q6CiAgICBpZiBhd2FpdCBldi5jb3VudChkYiwgaXRlbV9pZCkgPj0gc2V0dGluZ3MuTUFYX1BIT1RPU19QRVJfSVRFTToKICAgICAgICByYWlzZSBIVFRQRXhjZXB0aW9uKDQwOSwgInBob3RvX2xpbWl0X3JlYWNoZWQiKQogICAganBlZywgdywgaCA9IGF3YWl0IF9yZWFkKHBob3RvKQogICAgcGlkID0gYXdhaXQgZXYuc3RvcmUoZGIsIG1vZHVsZSwgcmVmX2lkLCBpdGVtX2lkLCBqcGVnLCB3LCBoKQogICAgYXdhaXQgYXVkaXQuYXBwZW5kKGRiLCAiZXZpZGVuY2UiLCAicGhvdG9fc3RvcmVkIiwgeyJtb2R1bGUiOiBtb2R1bGUsICJyZXZpZXdfaXRlbSI6IGl0ZW1faWQsICJwaG90byI6IHBpZH0pCiAgICBuID0gYXdhaXQgZXYuY291bnQoZGIsIGl0ZW1faWQpCiAgICBhd2FpdCBkYi5jb21taXQoKQogICAgcmV0dXJuIHsic3RhdHVzIjogInN0b3JlZCIsICJwaG90b19pZCI6IHBpZCwgInBob3RvcyI6IG4sICJtYXhfcGhvdG9zIjogc2V0dGluZ3MuTUFYX1BIT1RPU19QRVJfSVRFTSwgIm5vdGUiOiBOT1RFfQoKCkByb3V0ZXIucG9zdCgiL3JlcG9ydC9waG90byIpCmFzeW5jIGRlZiByZXBvcnRfcGhvdG8ocmVjZWlwdDogc3RyID0gRm9ybSguLi4pLCBkZWxldGVfY29kZTogc3RyID0gRm9ybSguLi4pLCBwaG90bzogVXBsb2FkRmlsZSA9IEZpbGUoLi4uKSwKICAgICAgICAgICAgICAgICAgICAgICBkYjogQXN5bmNTZXNzaW9uID0gRGVwZW5kcyhnZXRfZGIpKToKICAgICIiIlRoZSByZWNlaXB0IGFuZCBkZWxldGUgY29kZSBwcm92ZSB0aGUgcGhvdG8gY29tZXMgZnJvbSB0aGUgcGVyc29uIHdobyBmaWxlZCB0aGUgcmVwb3J0LiIiIgogICAgcmVwID0gKGF3YWl0IGRiLmV4ZWN1dGUoc2VsZWN0KFJlcG9ydCkud2hlcmUoUmVwb3J0LnJlY2VpcHRfY29kZSA9PSByZWNlaXB0LnN0cmlwKCkpKSkuc2NhbGFyX29uZV9vcl9ub25lKCkKICAgIGlmIHJlcCBpcyBOb25lIG9yIG5vdCB2ZXJpZnlfZGVsZXRlX2NvZGUocmVwLmluY2lkZW50X2lkLCBkZWxldGVfY29kZSk6CiAgICAgICAgcmFpc2UgSFRUUEV4Y2VwdGlvbig0MDQsICJub3RfZm91bmRfb3JfaW52YWxpZF9jb2RlIikKICAgIGl0ZW0gPSAoYXdhaXQgZGIuZXhlY3V0ZShzZWxlY3QoUmV2aWV3SXRlbSkud2hlcmUoCiAgICAgICAgUmV2aWV3SXRlbS5zb3VyY2VfbW9kdWxlID09ICJvYnNlcnZlIiwgUmV2aWV3SXRlbS5yZWZfaWQgPT0gcmVwLmluY2lkZW50X2lkKSkpLnNjYWxhcnMoKS5maXJzdCgpCiAgICBpZiBpdGVtIGlzIE5vbmU6CiAgICAgICAgcmFpc2UgSFRUUEV4Y2VwdGlvbig0MDQsICJub3RfZm91bmRfb3JfaW52YWxpZF9jb2RlIikKICAgIHJlcC5oYXNfcGhvdG9fZXZpZGVuY2UgPSBUcnVlCiAgICByZXR1cm4gYXdhaXQgX3NhdmUoZGIsICJvYnNlcnZlIiwgcmVwLmluY2lkZW50X2lkLCBpdGVtLmlkLCBwaG90bykKCgpAcm91dGVyLnBvc3QoIi9jbGFpbS9waG90byIpCmFzeW5jIGRlZiBjbGFpbV9waG90byhyZXZpZXdfaXRlbV9pZDogaW50ID0gRm9ybSguLi4pLCB1cGxvYWRfdG9rZW46IHN0ciA9IEZvcm0oLi4uKSwgcGhvdG86IFVwbG9hZEZpbGUgPSBGaWxlKC4uLiksCiAgICAgICAgICAgICAgICAgICAgICBkYjogQXN5bmNTZXNzaW9uID0gRGVwZW5kcyhnZXRfZGIpKToKICAgICIiIlRoZSB1cGxvYWRfdG9rZW4gY29tZXMgZnJvbSB0aGUgUE9TVCAvdjEvY2xhaW0gcmVzcG9uc2UuIiIiCiAgICBpdGVtID0gYXdhaXQgZGIuZ2V0KFJldmlld0l0ZW0sIHJldmlld19pdGVtX2lkKQogICAgaWYgaXRlbSBpcyBOb25lIG9yIGl0ZW0uc291cmNlX21vZHVsZSAhPSAiY2xhaW0iIG9yIFwKICAgICAgICAgICAgbm90IHZlcmlmeV9kZWxldGVfY29kZShmImNsYWltLXtyZXZpZXdfaXRlbV9pZH0iLCB1cGxvYWRfdG9rZW4pOgogICAgICAgIHJhaXNlIEhUVFBFeGNlcHRpb24oNDA0LCAibm90X2ZvdW5kX29yX2ludmFsaWRfY29kZSIpCiAgICByZXR1cm4gYXdhaXQgX3NhdmUoZGIsICJjbGFpbSIsIGl0ZW0ucmVmX2lkLCBpdGVtLmlkLCBwaG90bykKCgpAcm91dGVyLmdldCgiL3F1ZXVlL3tpdGVtX2lkfS9waG90b3MiLCBkZXBlbmRlbmNpZXM9W0RlcGVuZHMocmVxdWlyZV9hZG1pbildKQphc3luYyBkZWYgbGlzdF9waG90b3MoaXRlbV9pZDogaW50LCBkYjogQXN5bmNTZXNzaW9uID0gRGVwZW5kcyhnZXRfZGIpKToKICAgIHJvd3MgPSAoYXdhaXQgZGIuZXhlY3V0ZShzZWxlY3QoRXZpZGVuY2VQaG90bykud2hlcmUoRXZpZGVuY2VQaG90by5yZXZpZXdfaXRlbV9pZCA9PSBpdGVtX2lkKQogICAgICAgICAgICAgICAgICAgICAgICAgICAgIC5vcmRlcl9ieShFdmlkZW5jZVBob3RvLmNyZWF0ZWRfYXQpKSkuc2NhbGFycygpLmFsbCgpCiAgICByZXR1cm4geyJpdGVtcyI6IFt7InBob3RvX2lkIjogci5waG90b19pZCwgIndpZHRoIjogci53aWR0aCwgImhlaWdodCI6IHIuaGVpZ2h0LAogICAgICAgICAgICAgICAgICAgICAgICJjcmVhdGVkX2F0Ijogci5jcmVhdGVkX2F0Lmlzb2Zvcm1hdCgpIGlmIHIuY3JlYXRlZF9hdCBlbHNlIE5vbmV9IGZvciByIGluIHJvd3NdfQoKCkByb3V0ZXIuZ2V0KCIvZXZpZGVuY2Uve3Bob3RvX2lkfSIsIGRlcGVuZGVuY2llcz1bRGVwZW5kcyhyZXF1aXJlX2FkbWluKV0pCmFzeW5jIGRlZiBnZXRfcGhvdG8ocGhvdG9faWQ6IHN0ciwgZGI6IEFzeW5jU2Vzc2lvbiA9IERlcGVuZHMoZ2V0X2RiKSk6CiAgICBpZiBub3QgcmUuZnVsbG1hdGNoKHIiWzAtOWEtZl17MzJ9IiwgcGhvdG9faWQpIG9yIGF3YWl0IGRiLmdldChFdmlkZW5jZVBob3RvLCBwaG90b19pZCkgaXMgTm9uZToKICAgICAgICByYWlzZSBIVFRQRXhjZXB0aW9uKDQwNCwgInVua25vd25fcGhvdG8iKQogICAgcGF0aCA9IGV2LmZvbGRlcigpIC8gZiJ7cGhvdG9faWR9LmpwZyIKICAgIGlmIG5vdCBwYXRoLmV4aXN0cygpOgogICAgICAgIHJhaXNlIEhUVFBFeGNlcHRpb24oNDA0LCAidW5rbm93bl9waG90byIpCiAgICByZXR1cm4gRmlsZVJlc3BvbnNlKHBhdGgsIG1lZGlhX3R5cGU9ImltYWdlL2pwZWciLAogICAgICAgICAgICAgICAgICAgICAgICBoZWFkZXJzPXsiQ2FjaGUtQ29udHJvbCI6ICJuby1zdG9yZSIsICJYLUNvbnRlbnQtVHlwZS1PcHRpb25zIjogIm5vc25pZmYifSkK",
 "scripts/add_evidence_table.py": "IiIiQ3JlYXRlcyB0aGUgZXZpZGVuY2VfcGhvdG9zIHRhYmxlLiBTYWZlIHRvIHJ1biBtb3JlIHRoYW4gb25jZS4iIiIKaW1wb3J0IGFzeW5jaW8KCmZyb20gc3FsYWxjaGVteSBpbXBvcnQgdGV4dApmcm9tIHNxbGFsY2hlbXkuZXh0LmFzeW5jaW8gaW1wb3J0IGNyZWF0ZV9hc3luY19lbmdpbmUKCmZyb20gYXBwLmNvcmUuY29uZmlnIGltcG9ydCBzZXR0aW5ncwoKU1FMID0gWwogICAgIiIiQ1JFQVRFIFRBQkxFIElGIE5PVCBFWElTVFMgZXZpZGVuY2VfcGhvdG9zICgKICAgICAgICBwaG90b19pZCBWQVJDSEFSKDMyKSBQUklNQVJZIEtFWSwKICAgICAgICBtb2R1bGUgVkFSQ0hBUigyMCkgTk9UIE5VTEwsCiAgICAgICAgcmVmX2lkIFZBUkNIQVIoNDApIE5PVCBOVUxMLAogICAgICAgIHJldmlld19pdGVtX2lkIElOVEVHRVIgTk9UIE5VTEwsCiAgICAgICAgc2l6ZV9ieXRlcyBJTlRFR0VSIE5PVCBOVUxMLAogICAgICAgIHdpZHRoIElOVEVHRVIgTk9UIE5VTEwsCiAgICAgICAgaGVpZ2h0IElOVEVHRVIgTk9UIE5VTEwsCiAgICAgICAgY3JlYXRlZF9hdCBUSU1FU1RBTVAgV0lUSE9VVCBUSU1FIFpPTkUgREVGQVVMVCBub3coKSkiIiIsCiAgICAiQ1JFQVRFIElOREVYIElGIE5PVCBFWElTVFMgaXhfZXZpZGVuY2VfcGhvdG9zX2l0ZW0gT04gZXZpZGVuY2VfcGhvdG9zIChyZXZpZXdfaXRlbV9pZCkiLAogICAgIkNSRUFURSBJTkRFWCBJRiBOT1QgRVhJU1RTIGl4X2V2aWRlbmNlX3Bob3Rvc19yZWYgT04gZXZpZGVuY2VfcGhvdG9zIChtb2R1bGUsIHJlZl9pZCkiLApdCgoKYXN5bmMgZGVmIG1haW4oKToKICAgIGVuZ2luZSA9IGNyZWF0ZV9hc3luY19lbmdpbmUoc2V0dGluZ3MuYXN5bmNfZGF0YWJhc2VfdXJsLCBjb25uZWN0X2FyZ3M9eyJzc2wiOiAicmVxdWlyZSJ9KQogICAgYXN5bmMgd2l0aCBlbmdpbmUuYmVnaW4oKSBhcyBjb25uOgogICAgICAgIGZvciBzdG10IGluIFNRTDoKICAgICAgICAgICAgYXdhaXQgY29ubi5leGVjdXRlKHRleHQoc3RtdCkpCiAgICAgICAgbiA9IChhd2FpdCBjb25uLmV4ZWN1dGUodGV4dCgiU0VMRUNUIGNvdW50KCopIEZST00gZXZpZGVuY2VfcGhvdG9zIikpKS5zY2FsYXJfb25lKCkKICAgIGF3YWl0IGVuZ2luZS5kaXNwb3NlKCkKICAgIHByaW50KGYiZXZpZGVuY2VfcGhvdG9zIHRhYmxlIHJlYWR5ICh7bn0gcGhvdG9zKSIpCgoKYXN5bmNpby5ydW4obWFpbigpKQo="
}


def edit(path: str, old: str, new: str) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    if new in s:
        print(f"  {path}: already done")
        return
    if s.count(old) != 1:
        sys.exit(f"STOP: could not find the expected text in {path}. Send me this message.")
    p.write_text(s.replace(old, new), encoding="utf-8")
    print(f"  {path}: updated")


def append_once(path: str, marker: str, text: str) -> None:
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    if marker in s:
        print(f"  {path}: already done")
        return
    p.write_text(s.rstrip("\n") + "\n" + text, encoding="utf-8")
    print(f"  {path}: updated")


if not Path("app/api/v1/router.py").exists():
    sys.exit("STOP: run this from the backend folder (the one that contains app/).")

for path, b64 in NEW.items():
    Path(path).write_text(base64.b64decode(b64).decode("utf-8"), encoding="utf-8")
    print(f"  {path}: written")

append_once("app/models/schema.py", "class EvidencePhoto(Base):", '''

class EvidencePhoto(Base):
    __tablename__ = "evidence_photos"
    photo_id: Mapped[str] = mapped_column(String(32), primary_key=True)
    module: Mapped[str] = mapped_column(String(20))  # observe|claim
    ref_id: Mapped[str] = mapped_column(String(40))
    review_item_id: Mapped[int] = mapped_column(Integer, index=True)
    size_bytes: Mapped[int] = mapped_column(Integer)
    width: Mapped[int] = mapped_column(Integer)
    height: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
''')
edit("app/models/__init__.py", "Advisory, Claim, CorpusDoc, EvidenceLog,", "Advisory, Claim, CorpusDoc, EvidenceLog, EvidencePhoto,")
edit("app/models/__init__.py", '"EvidenceLog", ', '"EvidenceLog", "EvidencePhoto", ')
edit("app/core/config.py", '    AUDIO_DIR: str = "static/audio"\n',
     '    AUDIO_DIR: str = "static/audio"\n    EVIDENCE_DIR: str = "private/evidence"  # never served publicly\n'
     '    MAX_PHOTO_BYTES: int = 6_000_000\n    MAX_PHOTOS_PER_ITEM: int = 3\n')
edit("app/api/v1/router.py", "from app.api.v1.endpoints import claim, geo,", "from app.api.v1.endpoints import claim, evidence, geo,")
edit("app/api/v1/router.py", '(observe, "observe"), (queue, "review-queue")', '(observe, "observe"), (evidence, "evidence"), (queue, "review-queue")')

# Deleting a report also deletes its photos.
edit("app/services/observe_service.py", "from app.ml import triage\n",
     "from app.ml import triage\nfrom app.services import evidence_service\n")
edit("app/services/observe_service.py",
     '    await audit.append(db, "observe", "report_deleted", {"incident_id": r.incident_id})\n',
     '    photos = await evidence_service.delete_for(db, "observe", r.incident_id)\n'
     '    await audit.append(db, "observe", "report_deleted", {"incident_id": r.incident_id, "photos_deleted": photos})\n')

# The rumour response carries a one-off token so the same person can attach photos.
edit("app/services/claim_service.py",
     '    return {"status": "queued", "review_item_id": item.id,',
     '    from app.core.privacy import delete_code\n'
     '    return {"status": "queued", "review_item_id": item.id, "upload_token": delete_code(f"claim-{item.id}"),')

# The review queue now needs the reviewer key to read (it holds report text), and shows photo counts.
edit("app/api/v1/endpoints/queue.py",
     '@router.get("/queue")\n',
     '@router.get("/queue", dependencies=[Depends(require_admin)])\n')
edit("app/api/v1/endpoints/queue.py",
     "from app.models import Advisory, Report, ResultFlag, ReviewItem\n",
     "from app.models import Advisory, EvidencePhoto, Report, ResultFlag, ReviewItem\n")
edit("app/api/v1/endpoints/queue.py",
     "    items = []\n    for i in rows:\n",
     "    photo_counts = {}\n"
     "    if rows:\n"
     "        photo_counts = {k: n for k, n in (await db.execute(\n"
     "            select(EvidencePhoto.review_item_id, func.count()).where(EvidencePhoto.review_item_id.in_([i.id for i in rows]))\n"
     "            .group_by(EvidencePhoto.review_item_id))).all()}\n\n"
     "    items = []\n    for i in rows:\n")
edit("app/api/v1/endpoints/queue.py",
     '"priority": round(i.priority, 2), "summary": i.summary, "status": i.status}',
     '"priority": round(i.priority, 2), "summary": i.summary, "status": i.status,\n'
     '                 "photo_count": photo_counts.get(i.id, 0)}')

for req in ("requirements.txt", "requirements-server.txt", "requirements-loose.txt"):
    if Path(req).exists():
        append_once(req, "Pillow", "Pillow\n")
append_once(".gitignore", "private/", "private/\n")
print("Done. Next: pip install Pillow   then   python -m scripts.add_evidence_table")

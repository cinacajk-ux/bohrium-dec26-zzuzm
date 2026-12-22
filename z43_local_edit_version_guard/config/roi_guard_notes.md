# Pixel-Diff ROI Mask & Hash-Chain Verification
- Compute SHA-256 and pixel-diff outside the requested ROI mask; require `0` unintended pixel drift outside ROI.
- Record `parent_hash -> edited_hash` in the version manifest for deterministic rollback.

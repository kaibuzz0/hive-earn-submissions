# HIVE-046 Product Fidelity Checker — candidate
Python 3.11+, NumPy and OpenCV (array arithmetic and image processing). Install `numpy opencv-python-headless` in your environment before offline use. No model weights or network calls at runtime.

Run `python -m unittest -v` and `python checker.py manifest.json --output report.json`.

Inputs: JSON array of reference/render paths relative to the manifest. Images must be segmented PNGs with alpha. Bounding-box normalization compensates for translation and approximately for scale; LAB chroma, aspect ratio/mask overlap, edge agreement and worst local color difference are scored independently. Minimum score determines verdict; default threshold 95. Scores are heuristic, not calibrated probabilities. The report identifies failing dimensions.

Original synthetic samples: identical and translated pass; color change, erased text, erased port, added part and added pattern flag. Two unittest methods including seven pair subtests and missing-file handling passed. No independent real-world benchmark. Rotation, viewpoint, illumination, occlusion, reflections, transparent materials and tiny details remain unvalidated; manual segmentation and review are required. No OCR or semantic logo recognition. Not a completed sponsor submission.

## Expanded validation

The implementation supports transparent PNGs and
opaque images with approximately uniform backgrounds.

Rotation normalization, tolerant edge matching and
local detail comparison address minor transformations.

Synthetic validation includes changed lettering,
moved ports, extra components, missing components,
color shifts, patterns, small markings, translation,
5-degree rotation, 25% resizing, lighting changes,
and three uniform backgrounds.

Acceptance threshold: 95.

Limitations: complex backgrounds, perspective changes,
occlusion, reflective and transparent products, and
very small defects remain unvalidated. Synthetic
results do not establish real-world accuracy.

AI-assisted implementation, human-operated testing.
License: MIT.

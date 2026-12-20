# Fictional character QC prototype
Python 3, OpenCV and NumPy. Run `python qc.py samples/manifest.json --output report.csv` or use JSON output. Run `python -m unittest -v` and `python fixtures.py` to regenerate original synthetic character sheets. References map fictional IDs to image lists; frames contain file and expected ID. Paths relative to manifest. Scores are pixel appearance similarity, not probabilities. Fixed normalized face and costume crops require consistently framed character sheets. Best match uses minimum of face and costume scores; ambiguous ties flag. Default threshold 90 is calibrated only on five synthetic examples (see calibration.json). Minor eye movement is tested, not full pose changes. No face recognition of real people, no landmark detection, no perspective, occlusion, 3D or lighting robustness established. Not a production-ready general animation verifier. AI-assisted prototype.

## Expanded implementation

Localized appearance comparison detects costume
pattern changes. Small displacement tolerance is
implemented using bounded image alignment.
Multiple reference images are supported and tested.
Calibration reports accuracy, false passes and false
flags across six thresholds on synthetic samples.
These results are not independent real-world validation.

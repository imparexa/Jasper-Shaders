"""Current terrain-occluded End volume and unchanged aurora tests."""
import runpy
from pathlib import Path
for name in ['test_end_volume_cache.py','test_end_celestial.py']:
 runpy.run_path(str(Path(__file__).with_name(name)),run_name='__main__')

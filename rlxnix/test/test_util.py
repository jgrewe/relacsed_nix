import json
import pathlib
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pandas as pd

from rlxnix.utils import util


def test_nix_metadata_to_dict_converts_properties_and_nested_sections():
    section = SimpleNamespace(
        props=[
            SimpleNamespace(name="amplitude", values=[1.5, 2.5], unit="mV"),
            SimpleNamespace(name="label", values=["test"], unit=None),
        ],
        sections=[
            SimpleNamespace(
                name="settings",
                props=[SimpleNamespace(name="count", values=[3], unit=None)],
                sections=[],
            )
        ],
    )

    assert util.nix_metadata_to_dict(section) == {
        "amplitude": ([1.5, 2.5], "mV"),
        "label": (["test"], ""),
        "settings": {"count": ([3], "")},
    }


def test_np_encoder_and_metadata_to_json_handle_numpy_scalars():
    assert util.np_encoder(np.int64(7)) == 7

    encoded = util.metadata_to_json({"integer": np.int64(7), "value": np.float32(1.25)})
    assert json.loads(encoded) == {"integer": 7, "value": 1.25}


def test_is_windows_path_detects_backslashes():
    assert util.is_windows_path(r"C:\data\recording.nix")
    assert not util.is_windows_path("data/recording.nix")


def test_convert_path_on_posix(monkeypatch):
    monkeypatch.setattr(pathlib.os, "sep", "/")

    assert util.convert_path(r"C:\data\recording.nix") == "C:/data/recording.nix"
    assert util.convert_path("data/recording.nix") == "data/recording.nix"


def test_convert_path_on_windows(monkeypatch):
    monkeypatch.setattr(pathlib.os, "sep", "\\")

    assert util.convert_path(r"C:\data\recording.nix") == r"C:\data\recording.nix"
    assert util.convert_path("data/recording.nix") == r"data\recording.nix"


def test_data_links_to_pandas_concatenates_frames_and_resets_index():
    first = pd.DataFrame({"value": [1]}, index=[4])
    second = pd.DataFrame({"value": [2]}, index=[8])
    first_link = Mock()
    first_link.to_pandas.return_value = first
    second_link = Mock()
    second_link.to_pandas.return_value = second

    result = util.data_links_to_pandas([first_link, second_link])

    expected = pd.DataFrame({"value": [1, 2]})
    pd.testing.assert_frame_equal(result, expected)
    first_link.to_pandas.assert_called_once_with()
    second_link.to_pandas.assert_called_once_with()

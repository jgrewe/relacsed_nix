from pathlib import Path

import h5py
import nixio
import pytest

import rlxnix as rlx


DATASET_FILE = Path(__file__).resolve().parents[2] / "data" / "2021-11-11-aa.nix"


@pytest.fixture
def dataset():
    dataset = rlx.Dataset(DATASET_FILE)
    try:
        yield dataset
    finally:
        dataset.close()


def test_open_and_close(dataset):
    assert dataset.is_open
    assert dataset.nix_file is not None
    assert dataset.name == str(DATASET_FILE)
    assert "2021-11-11" in dataset.recording_date
    assert str(dataset).startswith(dataset.name)

    dataset.close()

    assert not dataset.is_open
    assert dataset.nix_file is None


def test_repro_runs_and_lookup(dataset):
    repro_names = dataset.repros
    repro_runs = dataset.repro_runs()

    assert len(repro_names) == len(repro_runs) == 5
    assert dataset.repro_runs("sam") == dataset.repro_runs("SAM")
    assert len(dataset.repro_runs("SAM")) == 3
    assert dataset.repro_runs(repro_names[0], exact=True) == [repro_runs[0]]
    assert dataset.repro_runs("not-a-repro") == []

    assert repro_names[0] in dataset
    assert 0 in dataset
    assert dataset[repro_names[0]] is repro_runs[0]
    assert dataset[0] is repro_runs[0]

    with pytest.raises(KeyError):
        dataset["not-a-repro"]
    with pytest.raises(KeyError):
        dataset[len(repro_runs)]
    with pytest.raises(KeyError):
        object() in dataset


def test_find_stimuli_applies_name_and_filter(dataset):
    stimuli = dataset.find_stimuli("SAM")
    assert len(stimuli) == 6

    longest_duration = max(stimulus.duration for stimulus in stimuli)
    shorter_stimuli = dataset.find_stimuli(
        "SAM", filter_func=lambda stimulus: stimulus.duration < longest_duration
    )

    assert len(shorter_stimuli) < len(stimuli)
    assert all(stimulus.duration < longest_duration for stimulus in shorter_stimuli)
    assert dataset.find_stimuli("not-a-repro") == []


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError, match="does not exist"):
        rlx.Dataset(tmp_path / "missing.nix")


def test_invalid_nix_file_raises_value_error(tmp_path):
    filename = tmp_path / "invalid.nix"
    with h5py.File(filename, "w"):
        pass

    with pytest.raises(ValueError, match="not a valid nix-flavored hdf5 file"):
        rlx.Dataset(filename)


def test_nix_file_without_blocks_raises_value_error(tmp_path):
    filename = tmp_path / "empty.nix"
    with nixio.File.open(filename, nixio.FileMode.Overwrite):
        pass

    with pytest.raises(ValueError, match="does not contain any data"):
        rlx.Dataset(filename)

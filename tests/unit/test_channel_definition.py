#! /usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for channel associations in synthetic JP2 and JPH boxes."""

import struct

import pytest

from jpylyzer.boxes import BoxValidator


@pytest.mark.parametrize("verbose", [False, True])
@pytest.mark.parametrize("fmt, descriptions, valid, expected_result", [
    ('jp2', [(0, 0, 1), (1, 0, 2), (2, 0, 3)], True, True),
    ('jp2', [(0, 0, 1), (1, 0, 1), (2, 0, 3)], False, False),
    ('jp2', [(0, 0, 1), (1, 0, 2), (2, 0, 1)], False, False),
    ('jp2', [(0, 0, 1), (1, 1, 1), (2, 0, 2)], True, True),
    ('jp2', [(0, 0, 1), (1, 1, 1), (2, 1, 1)], False, False),
    ('jp2', [(0, 0, 1), (1, 1, 1), (1, 1, 2)], True, True),
    ('jp2', [(0, 0, 1), (1, 65535, 65535), (2, 65535, 65535)], True, True),
    ('jph', [(0, 0, 1), (1, 0, 1), (2, 0, 3)], True, None),
    ('jph', [(0, 0, 1), (1, 1, 0), (2, 2, 0)], False, None),
])
def test_channel_association_uniqueness(fmt, descriptions, valid,
                                        expected_result, verbose):
    """Duplicate specified pairs on distinct channels fail only in JP2."""
    contents = struct.pack('>H', len(descriptions))
    for description in descriptions:
        contents += struct.pack('>HHH', *description)
    options = {'validationFormat': fmt, 'verboseFlag': verbose,
               'nullxmlFlag': False, 'packetmarkersFlag': False}
    validator = BoxValidator(options, b'cdef', contents).validate()

    assert all(element.text is not False for element in validator.tests.iter()) is valid
    if fmt == 'jp2' and (verbose or not expected_result):
        assert validator.tests.findElementText('channelAssociationsAreUnique') is expected_result
    else:
        assert validator.tests.find('channelAssociationsAreUnique') is None
    assert list(zip(validator.characteristics.findAllText('cN'),
                    validator.characteristics.findAllText('cTyp'),
                    validator.characteristics.findAllText('cAssoc'))) == descriptions

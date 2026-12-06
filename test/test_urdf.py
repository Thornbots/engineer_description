"""Structural checks on the imported engineer URDF."""

import os
from pathlib import Path
import xml.etree.ElementTree as ET

PKG = Path(os.environ.get('ENGINEER_DESCRIPTION_DIR', Path(__file__).resolve().parents[1]))
ROOT = ET.parse(PKG / 'urdf' / 'engineer.urdf').getroot()
PREFIX = 'package://engineer_description/'


def test_single_tree_rooted_at_root():
    links = [link.get('name') for link in ROOT.findall('link')]
    assert len(links) == len(set(links)), 'duplicate link names'
    children = []
    for joint in ROOT.findall('joint'):
        parent = joint.find('parent').get('link')
        child = joint.find('child').get('link')
        assert parent in links and child in links, joint.get('name')
        children.append(child)
    assert len(children) == len(set(children)), 'a link has two parents'
    assert set(links) - set(children) == {'root'}


def test_meshes_resolve_in_this_package():
    for mesh in ROOT.iter('mesh'):
        uri = mesh.get('filename')
        assert uri.startswith(PREFIX), uri
        assert (PKG / uri[len(PREFIX):]).is_file(), uri


def test_movable_joints_have_axes_and_limits():
    for joint in ROOT.findall('joint'):
        kind = joint.get('type')
        if kind == 'fixed':
            continue
        assert joint.find('axis') is not None, joint.get('name')
        if kind in ('revolute', 'prismatic'):
            assert joint.find('limit') is not None, joint.get('name')

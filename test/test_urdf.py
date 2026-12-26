"""Structural checks on the imported engineer URDF."""

import os
from pathlib import Path
import struct
import xml.etree.ElementTree as ET

PKG = Path(os.environ.get('ENGINEER_DESCRIPTION_DIR', Path(__file__).resolve().parents[1]))
ROOT = ET.parse(PKG / 'urdf' / 'engineer.urdf').getroot()
PREFIX = 'package://engineer_description/'
FIELD_OF_VIEW = ('ir_fov', 'rgb_fov_cone')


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


def mesh_volume(path):
    """Volume in m^3 of a closed binary STL."""
    data = path.read_bytes()
    total = 0.0
    for i in range(struct.unpack_from('<I', data, 80)[0]):
        a, b, c = (struct.unpack_from('<3f', data, 96 + 50 * i + 12 * k) for k in range(3))
        total += (a[0] * (b[1] * c[2] - b[2] * c[1]) - a[1] * (b[0] * c[2] - b[2] * c[0])
                  + a[2] * (b[0] * c[1] - b[1] * c[0])) / 6
    return abs(total)


def test_link_densities_are_physical():
    for link in ROOT.findall('link'):
        mesh = link.find('visual/geometry/mesh')
        if mesh is None:
            continue
        name = link.get('name')
        if name in FIELD_OF_VIEW:
            assert link.find('inertial') is None, f'{name} is a view volume, not a part'
            continue
        mass = float(link.find('inertial/mass').get('value'))
        density = mass / mesh_volume(PKG / mesh.get('filename')[len(PREFIX):])
        assert 500 < density < 8000, f'{name}: {density:.0f} kg/m^3'


def test_total_mass_is_plausible():
    total = sum(float(mass.get('value')) for mass in ROOT.findall('link/inertial/mass'))
    # Estimated 24 kg; RM2027 ground robots are limited to 28-36 kg.
    assert 15 < total < 36


def principal_minors(a, b, c, d, e, f):
    """All principal minors of the symmetric matrix [[a, b, c], [b, d, e], [c, e, f]]."""
    determinant = a * (d * f - e * e) - b * (b * f - e * c) + c * (b * e - d * c)
    return (a, d, f), (a * d - b * b, a * f - c * c, d * f - e * e), (determinant,)


def test_inertias_are_physical():
    for link in ROOT.findall('link'):
        inertia = link.find('inertial/inertia')
        if inertia is None:
            continue
        xx, xy, xz, yy, yz, zz = (
            float(inertia.get(key)) for key in ('ixx', 'ixy', 'ixz', 'iyy', 'iyz', 'izz'))
        name = link.get('name')
        assert all(m > 0 for order in principal_minors(xx, xy, xz, yy, yz, zz) for m in order), name
        # A real body's second moments are positive semidefinite: each principal
        # moment is at most the sum of the other two, within export rounding.
        trace = xx + yy + zz
        second = principal_minors((yy + zz - xx) / 2, -xy, -xz,
                                  (xx + zz - yy) / 2, -yz, (xx + yy - zz) / 2)
        for degree, minors in enumerate(second, start=1):
            assert all(m >= -1e-5 * trace ** degree for m in minors), name

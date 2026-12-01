from tools.demos.output_history import archive_nets_build_outputs, archive_outputs


def test_prior_capture_is_recoverable_and_not_mistaken_for_new_output(tmp_path):
    meshes = tmp_path / "meshes"
    meshes.mkdir()
    mesh = meshes / "verts_0001.npy"
    mesh.write_bytes(b"old mesh")
    manifest = tmp_path / "sim_series.json"
    manifest.write_text("old manifest", encoding="utf8")
    history = archive_outputs(tmp_path, [manifest, mesh])
    assert not manifest.exists() and not mesh.exists()
    assert (history / "sim_series.json").read_text(encoding="utf8") == "old manifest"
    assert (history / "meshes" / mesh.name).read_bytes() == b"old mesh"
    mesh.write_bytes(b"new mesh")
    second = archive_outputs(tmp_path, [mesh])
    assert second != history
    assert (history / "meshes" / mesh.name).read_bytes() == b"old mesh"
    assert (second / "meshes" / mesh.name).read_bytes() == b"new mesh"


def test_shipped_build_preserves_preview_in_the_separate_review_directory(tmp_path):
    demos = tmp_path / 'demos'
    review = tmp_path / 'review'
    (demos / 'nets_showcase').mkdir(parents=True)
    review.mkdir()
    (demos / 'nets_showcase.blend').write_bytes(b'scene')
    (demos / 'nets_showcase' / 'meta.json').write_bytes(b'metadata')
    (review / 'nets_showcase_preview.png').write_bytes(b'preview')
    archive_nets_build_outputs(demos, review)
    assert next((demos / '.output-history').glob('run-*/nets_showcase.blend')).read_bytes() == b'scene'
    assert next((demos / '.output-history').glob('run-*/nets_showcase/meta.json')).read_bytes() == b'metadata'
    assert next((review / '.output-history').glob('run-*/nets_showcase_preview.png')).read_bytes() == b'preview'

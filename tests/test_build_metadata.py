from build_project import render_installer_script, render_version_info
from support_app.version import __version__, version_string, version_tuple


def test_version_is_clean_edition():
    assert __version__ == "2.0.0"
    assert version_tuple() == (2, 0, 0, 0)
    assert version_string() == "2.0.0.0"


def test_render_version_info(tmp_path):
    output = render_version_info(
        "config_files/version_info_main.txt", tmp_path / "version_info.txt"
    )
    text = output.read_text(encoding="utf-8")

    assert f"filevers={version_tuple()}" in text
    assert f"StringStruct('FileVersion', '{version_string()}')" in text
    assert "Macrosoft Connect Service Manager" in text


def test_render_installer_script(tmp_path):
    output = render_installer_script(
        "config_files/installer.iss", tmp_path / "installer.iss"
    )
    text = output.read_text(encoding="utf-8")

    assert f"AppVersion={__version__}" in text
    assert "AppName=Macrosoft Connect Service Manager" in text
    assert "OutputBaseFilename=MacrosoftConnectManagerInstaller" in text

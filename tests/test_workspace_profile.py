import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "workspace_profile.py"
SPEC = importlib.util.spec_from_file_location("workspace_profile", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
workspace_profile = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workspace_profile)


class ResolveProfileTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {
            "schema": 1,
            "boards": {
                "vendor/arm": {
                    "toolchains": ["arm-zephyr-eabi"],
                    "projects": ["cmsis", "hal_vendor"],
                    "blobs": [],
                },
                "vendor/riscv": {
                    "toolchains": ["riscv64-zephyr-elf"],
                    "projects": ["hal_vendor"],
                    "blobs": ["hal_vendor"],
                },
            },
        }

    def test_unions_multiple_board_requirements_deterministically(self):
        resolved = workspace_profile.resolve(
            {
                "schema": 1,
                "boards": ["vendor/riscv", "vendor/arm"],
                "smoke_board": "vendor/riscv",
                "extra": {"toolchains": [], "projects": ["mbedtls"], "blobs": []},
            },
            self.catalog,
        )

        self.assertEqual(
            resolved["toolchains"],
            ["arm-zephyr-eabi", "riscv64-zephyr-elf"],
        )
        self.assertEqual(resolved["projects"], ["cmsis", "hal_vendor", "mbedtls"])
        self.assertEqual(resolved["blobs"], ["hal_vendor"])
        self.assertEqual(
            resolved["west_project_filter"],
            r"-.*,+cmsis,+hal_vendor,+mbedtls",
        )

    def test_rejects_unknown_board(self):
        with self.assertRaisesRegex(workspace_profile.ProfileError, "unknown board"):
            workspace_profile.resolve(
                {"schema": 1, "boards": ["missing/board"]}, self.catalog
            )

    def test_rejects_smoke_board_outside_selection(self):
        with self.assertRaisesRegex(workspace_profile.ProfileError, "smoke_board"):
            workspace_profile.resolve(
                {
                    "schema": 1,
                    "boards": ["vendor/arm"],
                    "smoke_board": "vendor/riscv",
                },
                self.catalog,
            )


if __name__ == "__main__":
    unittest.main()

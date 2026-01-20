import os
import tempfile
import shutil
import json
import unittest

from detector import detect_mulesoft_project


class TestDetector(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_detect_with_mule_artifact_and_pom(self):
        # Create pom.xml with mule-maven-plugin
        pom_path = os.path.join(self.temp_dir, "pom.xml")
        with open(pom_path, "w", encoding="utf-8") as f:
            f.write('<project><build><plugin>mule-maven-plugin</plugin></build><mule.version>4.4.0</mule.version></project>')

        # Create mule-artifact.json
        artifact_path = os.path.join(self.temp_dir, "mule-artifact.json")
        with open(artifact_path, "w", encoding="utf-8") as f:
            json.dump({"minMuleVersion": "4.4.0"}, f)

        # Create a mule XML file with a Mule namespace
        mule_xml_dir = os.path.join(self.temp_dir, "src", "main", "mule")
        os.makedirs(mule_xml_dir, exist_ok=True)
        mule_xml_path = os.path.join(mule_xml_dir, "example.xml")
        mule_xml_content = '<mule xmlns="http://www.mulesoft.org/schema/mule/core"><flow name="f1"></flow></mule>'
        with open(mule_xml_path, "w", encoding="utf-8") as f:
            f.write(mule_xml_content)

        result = detect_mulesoft_project(self.temp_dir)

        self.assertIn(result["confidence"], ("HIGH", "MEDIUM"))
        self.assertTrue(result["isMuleSoftProject"])
        self.assertIn("Mule project directory found", result["reasons"]) or self.assertIn("Mule XML namespace detected", result["reasons"]) 

    def test_detect_no_mule_indicators(self):
        # empty directory should return NONE confidence
        result = detect_mulesoft_project(self.temp_dir)
        self.assertEqual(result["confidence"], "NONE")
        self.assertFalse(result["isMuleSoftProject"])


if __name__ == "__main__":
    unittest.main()

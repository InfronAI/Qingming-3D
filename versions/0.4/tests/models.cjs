// Use Khronos Group's optional glTF Validator on the actual binary media.
const { readFileSync, writeFileSync } = require("node:fs"),
  path = require("node:path");
const checker = require(
  require.resolve("gltf-validator", { paths: [process.cwd(), path.resolve(".tools/models")] }),
);
const home = process.argv[2] || "studio";
(async () => {
  for (const name of ["Weave", "Barge"]) {
    const file = name + ".glb",
      raw = readFileSync(path.join(home, file));
    const report = await checker.validateBytes(new Uint8Array(raw), {
      uri: file,
      writeTimestamp: false,
      maxIssues: 64,
    });
    const { numErrors, numWarnings, numInfos, messages } = report.issues;
    console.log(file, { numErrors, numWarnings, numInfos }, messages.slice(0, 2));
    if (numErrors || numWarnings) process.exitCode = 1;
    writeFileSync(path.join("review", name + "-gltf.json"), JSON.stringify(report, null, 2) + "\n");
  }
})();

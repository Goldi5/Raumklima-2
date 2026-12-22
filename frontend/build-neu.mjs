// Baut nur die Testkarte: node build-neu.mjs → test-oberflaeche/raumklima-neu.js
import * as esbuild from "esbuild";
await esbuild.build({ entryPoints: ["src/neu.js"], bundle: true, format: "iife", target: ["es2022"], minify: true, keepNames: true, charset: "utf8", legalComments: "none", outfile: "../test-oberflaeche/raumklima-neu.js", logLevel: "info", loader: { ".json": "json" } });

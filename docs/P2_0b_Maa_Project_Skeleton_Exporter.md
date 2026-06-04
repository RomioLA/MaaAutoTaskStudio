# P2-0b Maa Project Skeleton Exporter

## Current naming

- Current stage: **P2**
- Current work package: **P2-0: Maa Pipeline draft export / minimal replay route**
- Current subsection: **P2-0b: Maa project skeleton export**
- Code package version: **v0.1.0**

Plain language:

This tool puts the P2-0a `maa_pipeline_draft.json` into a minimal Maa project-like folder.

It generates:

```text
<trace>/p2_0b/
  maa_project/
    interface.json
    resource/
      pipeline/
        main.json
      image/
        ats_templates/
  p2_0b_export_manifest.json
  maa_project_export_report.md
```

## What this version does

- Reads `<trace>/p2_0a/maa_pipeline_draft.json`.
- Writes `interface.json`.
- Writes `resource/pipeline/main.json`.
- Creates `resource/image/`.
- Tries to copy template images referenced by the draft into `resource/image/ats_templates/`.
- Rewrites copied template paths inside `main.json`.
- Writes a human-readable report.

## What this version does NOT do

- Does not run MaaPiCli.
- Does not run real Maa.
- Does not click Leigod / vivo / any real window.
- Does not do UI validation.
- Does not prove the project can run.
- Does not add failure screenshots/logs.
- Does not handle P2-0c.

## Recommended command

Run from project root:

```powershell
Set-Location "D:\codex\MaaLab\MaaLeigodMvp"
python -m py_compile .\tools\p2_0b_export_maa_project_skeleton.py
python .\tools\p2_0b_export_maa_project_skeleton.py --trace ".\traces\trace_20260602_215943" --overwrite
```

Expected success output includes:

```text
[OK] P2-0b Maa project skeleton exported
ran MaaPiCli: no
ran real Maa/UI: no
```

## Output review

After export, inspect:

```text
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0b\maa_project\interface.json
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0b\maa_project\resource\pipeline\main.json
D:\codex\MaaLab\MaaLeigodMvp\traces\trace_20260602_215943\p2_0b\maa_project_export_report.md
```

Do not run MaaPiCli until the project explicitly enters **P2-0c** and the user approves the real-run boundary.

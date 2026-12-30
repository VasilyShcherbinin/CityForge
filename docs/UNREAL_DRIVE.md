# Drive Southampton

The **Drive Southampton** desktop shortcut selects the [City Centre build](../studies/city-centre/README.md), `/Game/CityForge/SurveyCentre06/L_SurveyCentre06`. It includes the [district environment](SOUTHAMPTON_AREAS.md). The [October afternoon](OCEAN_AUTUMN.md) map remains available. The [Pass 4B](OCEAN_FRONTS.md) photographic review map and earlier levels remain available.

The [Survey03 map](SURVEY.md) includes the Quay03 work plus the suspect-site revisions. Use `/Game/CityForge/Survey03/L_Survey03` with its own ground file and the updated plugin to drive under the Westquay footbridge.

The [Quay03 revision](QUAY.md) uses the same controls. Its level is `/Game/CityForge/Quay03/L_Quay03` and includes the earlier Empress Heights work.

The [Empress Heights study](EMPRESS_HEIGHTS.md) uses these controls in a separate level with the corrected College Street block. The desktop shortcut can point to that revision.

Open **Drive Southampton** on the desktop to start on Canute Road facing east toward Ocean Village. Click in the window and hold W. The shortcut runs UE 5.9 in standalone game mode and leaves any editor session open. To use Play in Editor instead, restart the editor after installing the plugin and open `/Game/CityForge/Drive/L_Drive`.

| Input | Action |
| --- | --- |
| W / Up | Accelerate forward |
| S / Down | Brake, then reverse |
| A and D / Left and Right | Steer |
| Space | Brake hard |
| C | Cycle chase, wide chase and front road view |
| Hold Q | Look back |
| R | Return to Canute Road |
| H | Toggle speed and controls |
| Esc | Exit standalone |

The hatchback has independent rolling wheels, steering, brake lights, engine audio and a speedometer in mph. Handling uses a kinematic bicycle model. The level keeps parked cars and removes stationary traffic from the driving lanes. There is no moving traffic or damage simulation.

The car follows the terrain triangles. A half-metre obstacle grid handles mapped structures, street obstacles and water. Some kerbs and small props have no collision. The grid has one height per location, so elevated crossings including Itchen Bridge are blocked. Use R if stuck. Driving changes exposure, shadow and ray-tracing budgets during play and restores the previous values on exit. The ray-tracing budget was tuned on a 24 GB GPU.

## Rebuild

Use PowerShell at the repository root with UE 5.9 Win64 and Visual Studio 2022 C++ tools. Compile the project plugin before opening the source project.

```powershell
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/build_drive.ps1 -Engine D:\UE_5.9 -LocalSdk
```

Omit `-LocalSdk` with a configured .NET Framework SDK. Otherwise the script verifies a Microsoft cabinet and extracts headers and AMD64 import libraries into the ignored runs directory for this build.

Complete [CityDetail](UNREAL_DISTRICT.md) in the source project and install it in SouthamptonMap. Keep its generated inputs and Python environments. With the source editor closed, generate the car and ground, then import into an empty Drive destination. Stop if any step fails.

```powershell
$env:PYTHONUTF8 = '1'
runs/street-venv/Scripts/python.exe scripts/unreal/drive_car.py
.venv/Scripts/python.exe scripts/unreal/drive_ground.py
.venv/Scripts/python.exe -m pytest tests/ocean -q
$editor = 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$source = (Resolve-Path unreal/CityForge/CityForge.uproject).Path
$script = (Resolve-Path scripts/unreal/drive_level.py).Path
$mcp = '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False'
& $editor $source "-ExecutePythonScript=$script" -Unattended -NoSound -NoSplash -NoSourceControl -RenderOffscreen $mcp | Out-Host
```

Confirm `CityForge Drive level saved` in the source project log. The importer copies CityDetail, checks mesh triangle counts and vertex colours, and assigns a game mode only on the copy. The installer checks the engine build ID and verifies file hashes. It refuses to replace existing driving content or a plugin.

```powershell
$target = "$HOME\Documents\Unreal Projects\SouthamptonMap\SouthamptonMap.uproject"
powershell.exe -NoProfile -ExecutionPolicy RemoteSigned -File scripts/unreal/install_drive.ps1 -Project $target -Editor $editor -DesktopShortcut
& $editor $target /Game/CityForge/Drive/L_Drive -game -windowed -ResX=1600 -ResY=900 -NoSplash -NoSourceControl $mcp -CFDriveCheck -AudioMixer -RenderOffscreen -Unattended -log=DriveValidation.log | Out-Host
```

The automated drive exits after testing. Check the target project's `Saved/Logs/DriveValidation.log` for `CityForge Drive ready=1 meshes=13`, 16 successful checkpoints and `CityForge Drive checks passed=1`. Inspect DriveStart, DriveMotion, DriveTurn, DriveFront and DriveRear PNGs in `Saved/Screenshots`. The test exercises a short route, braking, reversing, steering, obstacle stopping, respawn and camera changes. It does not certify every road. This workflow targets editor standalone play. A packaged build would also need to stage the ground file and dynamically loaded assets.

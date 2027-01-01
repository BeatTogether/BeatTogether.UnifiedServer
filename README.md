# BeatTogether.UnifiedServer
A multiplayer private server for the modding community. Supports crossplay between PC and Quest.
UnifiedServer supports cross-version play between Beat Saber **1.40.8 and 1.47.0**.
Only these two releases are currently supported, even if the translator recognizes other versions.

## Note
If you are looking to just play BeatTogether you can download it for your respective platform at the links below. This repository is for contribution to the server that runs the matchmaking services.

PC: [here](https://github.com/pythonology/BeatTogether#installation).

Quest: [here](https://github.com/pythonology/BeatTogether.Quest#installation).

## Feeling adventurous? Want to host your own server?

### All in one server

Head to the releases tab and download the latest release.

### Ports
Make sure the following ports are accessible by the game

| Ports         | Protocol | Type                  |
| ------------- | -------- | --------------------- |
| 8989          | tcp      | master/status endoint |
| 30000-30500   | udp      | dedicated endpoints   |

### Setting up the config
Keep the supported versions in **one matchmaking range** so they can share lobbies.
`Status.MinimumAppVersion` sets the minimum shown to clients. The range endpoints
set the matchmaking boundaries. DedicatedServer checks the exact game version and
compatibility ID when a player connects, so an unsupported version inside the range
can still reach matchmaking before being rejected.

`appsettings.json`
```jsonc
{
  "Urls": "http://0.0.0.0:8989", //ip that gamelift listens on, and that the status api uses
  "Serilog": {
    "File": {
      "Path": "logs/BeatTogether.MasterServer-{Date}.log" //log file name
    },
    "MinimumLevel": { //Logging levels
      "Default": "Information",
      "Overrides": {
        "Microsoft": "Warning"
      }
    }
  },
  "Status": { //Status api configuration
    "MinimumAppVersion": "1.40.8",             // Minimum game version to join
    "ServerDisplayName": "BeatTogether server",// The name of your server
    "ServerDescription": "",                   // The description of your server
    "ServerImageUrl": "",                      // The icon displayed for your server
    "MaxPlayers": 30,                          // Max players that can join a lobby in your server (Not used yet but planned)
    "UseSsl": false,                           // Whether this server uses Ssl
    "ServerSupportsPPModifiers": true,         // Whether your server supports the ability for players to select seperate gameplay modifiers
    "ServerSupportsPPDifficulties": true,      // Whether your server supports the ability for players to select their own difficulties in gameplay
    "ServerSupportsPPMaps": false,              // Whether your server supports the ability for players to play different beatmaps at the same time (Currently not used)
    "RequiredMods": [                          // minimum required mod versions, if installed. Used when we know there is a mod that causes issues with multiplayer, and informs the client to use a newer version of that mod to prevent game crashes
      {
        "id": "MultiplayerCore",
        "version": "1.2.0"
      },
      {
        "id": "BeatTogether",
        "version": "2.0.1"
      },
      {
        "id": "BeatSaberPlus_SongOverlay",
        "version": "4.6.1"
      },
      {
        "id": "EditorEX",
        "version": "1.2.0"
      },
      {
        "id": "LeaderboardCore",
        "version": "1.2.2"
      }
    ]
  },
  "Quickplay": {
    "PredefinedPacks": [                       // What level packs can appear in quickplay
      {
        "order": 0,
        "packId": "ALL_LEVEL_PACKS"
      },
      {
        "order": 1,
        "packId": "BUILT_IN_LEVEL_PACKS"
      }
    ],
    "LocalizedCustomPacks": [
      {
        "serializedName": "customlevels",      // Adds custom levels pack option to quickplay
        "order": 2,
        "localizedNames": [
          {
            "language": "English",
            "packName": "Custom"
          }
        ],
        "packIds": [
          "custom_levelpack_CustomLevels"
        ]
      }
    ]
  },
  "ServerConfiguration": {
    // One cross-version lobby pool for 1.40.8 and 1.47.0.
    "VersionRanges": [
      {
        "MinVersion": "1.40.8",
        "MaxVersion": "1.47.0"
      }
    ],
    "HostEndpoint": "127.0.0.1",     // The endpoint that is used to host lobbies
    "AuthenticateClients": true,      // Whether clients should be authenticated
    "BasePort": 30000,               // The ports for individual lobbies start here
    "MaximumSlots": 10000            // Max number of lobbies
  }
}
```
Notes:
If not hosting locally then,
You will need to set `HostEndpoint` to your public facing ip address.
You will need to port forward the port `8989` (The port in the api url) and all the ports between `BasePort` and `BasePort` + `MaximumSlots`.

#### BeatTogether Mod Configuration
If not local, then set every occurance of `127.0.0.1` in the config below, to the `HostEndpoint` from the configuration above

`BeatTogether.json` in `BeatSaber/Userdata/` (PC) `/sdcard/ModData/com.beatgames.beatsaber/Configs/` (Quest)
```
{
  ...
  "Servers": [
    ...
    {
      "ServerName": "Local",
      "HostName": "127.0.0.1",
      "ApiUrl": "http://127.0.0.1:8989",
      "StatusUri": "http://127.0.0.1:8989/status",
      "MaxPartySize": 30,
    },
    ...
  ]
  ...
}

```



### Master-Dedi node based system for scalability

We haven't written a official version of server hosting yet, but here is a guide from a fellow community member!

Guide: [here](https://github.com/qe201020335/BeatTogether-DockerCompose#how-to-host).


# Development
## Linux release builds

Clone with submodules or run `git submodule update --init --recursive` to use the pinned commits.
Use the .NET 10 SDK. Only UnifiedServer targets .NET 10. Its referenced server libraries still target .NET 6.
Publish the host project with an explicit target runtime. For example, on Linux ARM64 run

```sh
dotnet publish BeatTogether.UnifiedServer/BeatTogether.UnifiedServer.csproj -c Release -r linux-arm64 --self-contained true -o out
python3 tests/smoke.py out arm64
```

For x86-64 use `linux-x64` and `x64`. Run the smoke test on the target architecture.
The x64 ENet library comes from the dedicated submodule. The ARM64 library comes
from the previous local UnifiedServer Linux ARM64 publish (SHA-256
`b28bc97117cbe92121711794de58d38d907efbb73c2e7f48c2a1206000128ddc`).
When updating ENet, check both builds.

## Publishing a release

Before tagging, update `<Version>` in the UnifiedServer project and list the
supported Beat Saber releases in `supported-versions.json`. This file controls
Docker aliases only. Keep the server description and matchmaking settings in sync.

1. On GitHub, create a release from the desired commit using a version tag such as
   `1.2.0` or `v1.2.0`. Use a commit that contains the release workflow.
2. Enter your release notes, or use **Generate release notes** and edit them.
   Leave the assets empty. For a preview use a tag such as `1.2.0-rc.1` and mark
   the release as a prerelease.
3. Publish the release. GitHub Actions tests the three platforms before attaching
   `linux-arm64.zip`, `linux-x64.zip`, `win-x64.zip` and `SHA256SUMS.txt`.
   The downloads appear after the workflow finishes. Existing notes are preserved.

The workflow publishes a multi-architecture Linux image to GHCR. Only a stable
release marked **Latest** by GitHub at build time updates Docker's `latest` tag
and the major, minor and game aliases. For example, `bs-1.40.8` and `bs-1.47.0`
point to the latest stable image built with those versions listed. Removing a
version leaves its existing tag pointing to the last compatible image. A branch push, a tag push alone, saving a draft
or editing release notes does not move `latest`. If a job fails, rerun failed jobs
in Actions. The upload step will not overwrite existing release assets.

# EV Revival Local • fulfilment review before publication

The proposed written offer uses LGPL 2.1 §6(c). The distributor must be able to
supply everything specified in §6(a). Do not publish the offer until the owner
accepts the commitment and a recipient can complete the following test.

1. Match the 2026-11-17 factory hash in approved-releases.json and the application
   ELF hash 8200021c4954ef6b5c4a780c7229515b7e1fde2ecbf42fd31d1736e1e18a34b7.
   Keep the original build and sources in controlled storage. Never put a
   full development archive, credentials or debug ELF in the Pages directory.
2. In the matching private project run a clean verbose PlatformIO build for
   cyd_local_ocpp. Use espressif32 8.0.0, framework 4.30312.261024, SDK 3.3.12
   and toolchain 14.2.0+20260121. Compare the output with the release and
   account for any differences before accepting replacement objects.
3. Collect the relocatable application objects for main.cpp, nfc_reader.cpp
   and touch.cpp. Check the link map for any additional application inputs.
   A final ELF, map or factory binary alone cannot replace these objects.
   Inspect for credentials, local paths and debug source. Preserve relocations.
4. Include complete matching Arduino-ESP32 and WebSockets sources, any changes,
   build scripts, interface definitions, configuration, library snapshots,
   linker scripts, required SDK archives, notices and tools under their terms.
   Provide reproducible commands to compile the libraries, link the application
   objects and create a flashable image. Record checksums and tool versions.
5. On a clean machine without application source, reproduce the baseline. Then
   change a linked function in each LGPL library separately, rebuild and verify
   both changes reach the respective images. Record commands, maps and hashes.
   Test on an isolated compatible board before signing off.
6. Verify the support inbox and a complete electronic delivery. Retain the kit
   and service requests for at least three years after the last distribution.
   Repeat for each new release. Review earlier recipients separately.

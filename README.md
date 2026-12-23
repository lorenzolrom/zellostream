# zellostream
Python scripts to stream audio one way to a Zello channel.  Designed for Python 3.X

Acquires audio from a sound card or UDP port to send to Zello.  (UDP support is designed for use with trunk-recorder and the [simplestream plugin](https://github.com/robotastic/trunk-recorder/blob/master/docs/CONFIGURE.md#simplestream-plugin)).

Create a developer account with Zello to get credentials.  Set up a different account than what you normally use for Zello, as trying to use this script with the same account that you're using on your mobile device will cause problems.

For Zello consumer network:
- Go to https://developers.zello.com/ and click Login
- Enter your Zello username and password. If you don't have Zello account download Zello app and create one.
- Complete all fields in the developer profile and click Submit
- Click Keys and Add Key
- Copy and save Sample Development Token, Issuer, and Private Key. Make sure you copy each of the values completely using Select All.
- Click Close
- Copy the Private Key into a file called privatekey.pem that's in the same folder as the script.
- The Issuer value goes into config.json.

For Zello Work network:
- The issuer and private key are not needed if zello_work_account_name is defined.

## config.json
- username:  Zello account username to use for streaming
- password:  Zello account password to use for streaming
- zello_channel:  name of the zello channel to stream to
- issuer:  Issuer credential from Zello account (see above)
- vox_silence_time:  Time in seconds of detected silence before streaming stops. Default: 3
- audio_threshold:  Audio detected above this level will be streamed. Default: 1000
- audio_source: Set to "Sound Card" (default) or "UDP"
- input_device_index:  Index of the audio input device to use for streaming when audio_source is set to "Sound Card". Use list_devices.py to find the right index. Default 0
  - Use list_devices_portaudio.py to find the right index.
- output_device_index:  Index of the audio output device to use for streaming from Zello. Default 0
  - Use list_devices_portaudio.py to find the right index.
- zello_sample_rate: Sample rate of the stream sent to Zello (samples per seconds). Default: 16000
- audio_input_sample_rate: Sample rate of the audio device or UDP stream (samples per seconds). Default: 48000 (set to 8000 or use with UDP stream from trunk-recorder)
- audio_input_channels: Number of audio channels in the device. 1 for mono, 2 for stereo. Default 1
- input_pulse_name: Used to re-route input from a Pulseaudio device. This is the name of the device.  Not applicable on Windows.
  - Use list_devices_pulseaudio.py to find the right device name
- in_channel_config: Channel to send. "mono" for mono device. "left", "right" or "mix" for stereo device. Default: mono
- audio_output_sample_rate: Sample rate of the output audio device (samples per seconds). Default: 48000
- audio_output_channels: Number of audio channels in the output device. 1 for mono, 2 for stereo. Default 1
- audio_output_volume: Volume multiplier for Zello -> radio audio. Default 1
- output_pulse_name: Used to re-route output to a Pulseaudio device. This is the name of the device.  Not applicable on Windows.
  - Use list_devices_pulseaudio.py to find the right device name
- ptt_on_command: Optional command to execute to turn host PTT on when receiving audio from Zello. It is in the form of a list of command followed by its arguments
- ptt_off_command: Optional command to execute to turn host PTT off when audio from Zello has finished. It is in the form of a list of command followed by its arguments
- ptt_off_delay: Delay in seconds applied before sending the PTT off command. Covers possible delay to play the stream entirely. Default 2 seconds.
- ptt_serial_port: Serial port whose RTS line keys the radio, e.g. "/dev/ttyUSB0" or "COM3". Leave unset to disable serial PTT
- ptt_rts_invert: Set to true if the interface needs RTS low to key. Default false
- cor_serial_port: Serial port whose CTS line signals that the radio is receiving. When set, it is used instead of VOX (audio_threshold). May be the same port as ptt_serial_port. Unset by default
- cor_cts_invert: Set to true if CTS is low while the radio is receiving. Default false
- cor_cts_debounce_ms: How long CTS must hold a new state before it counts, in milliseconds. Default 30
- logging_level: Set Python logging module to this level. Can be "critial", "error", "warning", "info" or "debug". Default "warning".
- TGID_in_stream: Only used when audio_source is set to "UDP". When true, a four-byte talkgroup ID is expected prior to the audio data in each incoming UDP packet and only the talkgroup specified in TGID_to_play will be streamed.  Default is false.
- TGID_to_play: Only used when audio_source is set to "UDP". When TGID_in_stream is set to true, the integer in this field specifies which talkgroup ID will be streamed. Default 70000
- UDP_PORT: Only used when audio_source is set to "UDP". UDP port to listen for oncompressed PCM audio on.  Audio received on this port will be compressed and streamed to Zello. Default 9123
- zello_work_account_name: Use only when streaming to a ZelloWork account. Include just the zellowork subdomain name here. If you access your zello work account at https://zellostream.zellowork.com, your subdomain would just be zellostream. If left blank, the public zello network will be used.
- playback_buffer_ms: Jitter buffer for Zello -> radio audio. Incoming audio is held this long before playback starts so late network packets don't become gaps on the air. Short network stalls are filled with silence. Setting this, ptt_lead_in_ms, ptt_tail_ms or min_incoming_ms switches to buffered playback, where PTT is keyed once there is audio to play instead of at stream start. With none of them set, PTT is keyed at stream start and audio is played as it arrives. Default 0 (off)
- ptt_lead_in_ms: Wait after PTT is keyed (ptt_on_command has finished) and before the audio, so the radio is transmitting (and receivers have opened) before the first word. PTT is keyed once the jitter buffer has filled. Default 0
- min_incoming_ms: Zello streams with less audio than this are dropped without keying the radio (e.g. a squelch-tail blip from another gateway). Default 0 (off)
- vox_mute_during_playback: Half duplex. While Zello audio is being played to the radio, and for vox_holdoff_ms after PTT is released, VOX/COR is ignored, so the gateway never sends its own transmission or the radio's TX->RX squelch tail back to the channel (which other gateways would then transmit). Turn this on when more than one radio gateway shares a channel. Leave it off for a repeater where users may reply within vox_holdoff_ms. Default false
- vox_holdoff_ms: How long after PTT release VOX stays muted. Only used when vox_mute_during_playback is true. Default 1500
- vox_attack_ms: Audio must stay above audio_threshold this long before a stream is opened; the audio heard during that time is still sent. Filters short noise bursts. Default 0
- ptt_tail_ms: Silence played after the last audio before PTT is released, so the end of the last word leaves the sound card. Applied before ptt_off_delay. Default 0
- radio_tx_highpass_hz: High-pass filter on Zello -> radio audio (e.g. 300). Removes bass that muddies FM voice, wastes deviation and sits on top of CTCSS/DPL. 0 disables. Default 0
- usb_buzz_cancel: When true, removes the 1 kHz USB frame buzz (plus harmonics) that CM108-based interfaces such as the Repeater Builder RIM Lite / RIM Max add to the sound card input. Works by subtracting a running average of the repeating 1 ms pattern, so voice is left essentially untouched. Requires audio_input_sample_rate to be a multiple of usb_buzz_hz (use 48000). Default false
- usb_buzz_hz: Repetition rate of the noise to cancel. Default 1000
- usb_buzz_time_constant: How quickly (seconds) the canceller learns the noise pattern. Longer = narrower notches. Default 0.25

## Dependencies
### Windows
Requires these DLL files in the same directory:
- opus.dll (renamed from libopus-0.dll)
- libwinpthread-1.dll
- libgcc_s_sjlj-1.dll  

These can be obtained from the 'opusfile' download at http://opus-codec.org/downloads/

Requires pyaudio:
https://people.csail.mit.edu/hubert/pyaudio/

### Debian Linux

Install the following *before* installing Python requirements.

```
sudo apt-get install -y build-essential python3-dev python3.11-dev \
    portaudio19-dev libpulse0 libpulse-dev pulseaudio-utils pulseaudio
```

Enable PulseAudio daemon

```
systemctl --user enable --now pulseaudio.service pulseaudio.socket
```

#### Raspberry Pi Notes

The following two changes were made to prevent issues on a Raspberry Pi 3B.

The frame buffer was doubled:
```
frames_per_buffer=audio_chunk * 2
```

The stream will no longer raise exceptions on overflow; I found that the Pis would work just fine ignoring them.
```
data = stream.read(audio_chunk, exception_on_overflow=False)  
```

The audio going to the radio may be on the lower side.  Raise the output volume:

```
  pactl list sinks short
  pactl set-sink-volume <output name> 200%
```

The audio going to Zello may be too 'hot' and clip.  Decrease the input volume:
```
pactl list short sources
0	alsa_output.platform-3f00b840.mailbox.stereo-fallback.monitor	module-alsa-card.c	s16le 2ch 44100Hz	SUSPENDED
1	alsa_output.usb-C-Media_Electronics_Inc._USB_Audio_Device-00.analog-stereo.monitor	module-alsa-card.c	s16le 2ch 44100Hz	SUSPENDED
2	alsa_input.usb-C-Media_Electronics_Inc._USB_Audio_Device-00.mono-fallback	module-alsa-card.c	s16le 1ch 44100Hz	SUSPENDED
pactl set-source-volume 2 40%
```

### Required Python packages
```
pip3 install pycryptodome  
pip3 install pyaudio  
pip3 install pulsectl  
pip3 install websocket-client  
pip3 install numpy --upgrade  
pip3 install opuslib  
pip3 install soxr
```

`soxr` ships a prebuilt wheel for 64-bit Raspberry Pi OS (aarch64) on Python 3.9-3.12, so no extra build steps are needed there. On 32-bit Raspberry Pi OS (armv7l) it will build from source and needs a C++ compiler (`sudo apt-get install build-essential`); this only happens once at install time.

## Using zellostream.py with trunk-recorder
The [simplestream plugin](https://github.com/robotastic/trunk-recorder/blob/master/docs/CONFIGURE.md#simplestream-plugin) of trunk-recorder can be be used to send audio from trunk-recorder in real time, as it is being recorded.  zellostream.py can receive this audio and stream it to Zello with low latency.

zellostream.py sends audio to zello in the order recieved via UDP packets with no mixing or delays.  Therefore, only a single talkgroup should be sent to Zello using this method.  If audio from more than one talkgroup is sent and both are active at the same time, the audio from the two talkgroups will be interleaved and unintelligible.

A single talkgroup can be streamed in one of two ways:
- Configure the trunk-recorder simplestream plugin to only send audio from a single talkgroup with the "sendTGID" parameter set to false in the simplestream configuration.  In the zellostreamUDP.py config.json file, set TGID_in_stream to false.
- Configure the trunk-recorder simplesstream plugin to send audio from multiple talkgroups with the "sendTGID" parameter set to true in the simplestream configuration.  In the zellostreamUDP.py config.json file, set TGID_in_stream to true and TGID_to_play to the desired talkgroup ID to stream.


## Set zellostream as a daemon process

Create a new service file, e.g. `/etc/systemd/system/zellostream.service`.

```
sudo nano /etc/systemd/system/zellostream.service
```

Set up using the Python virtual environment

```
[Unit]
Description=Zello Stream Service
After=network.target

[Service]
WorkingDirectory=/home/pi/zellostream
ExecStart=/home/pi/zellostream/.venv/bin/python3 /home/pi/zellostream/zellostream.py
Restart=always
User=pi
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
```

Once saved, enable and start the service.

```
sudo systemctl daemon-reload
sudo systemctl enable zellostream.service
sudo systemctl start zellostream.service
```

Watch logs
```
journalctl -u zellostream.service -f
```

Disable or stop service
```
sudo systemctl stop zellostream.service
sudo systemctl disable zellostream.service

```

## Using a Repeater Builder RIM (CM108 USB interface)

These interfaces are a USB sound card with PTT on a GPIO pin instead of a serial port. The files in `contrib/rim` add PTT and a reliable start at boot. They have been used with a RIM Max (USB ID `0d8c:013a`) on Debian 13.

| File | Purpose |
|---|---|
| `rim_ptt.py` | Keys (`on`) or unkeys (`off`) the radio. |
| `99-rim.rules` | udev rule: gives the `plugdev` group access and creates `/dev/hidraw_rim0`, whichever USB port is used. |
| `zellostream-wait-ready` | Waits up to 45 s at boot for PulseAudio, the USB sound card and clock sync, then starts anyway. |
| `zellostream.service` | systemd unit that uses the files above. Use it instead of the unit in the previous section. |

The files assume user `pi` with user ID 1000 and the app in `/home/pi/zellostream`; edit the unit if yours differ. If `lsusb` shows a different product ID than `013a`, edit the udev rule.

Install the app and its dependencies first, then:

```
cd /home/pi/zellostream
sudo usermod -aG dialout,plugdev,audio pi
sudo loginctl enable-linger pi
sudo install -m 644 contrib/rim/99-rim.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
sudo udevadm trigger --subsystem-match=hidraw --action=add
sudo install -m 755 contrib/rim/zellostream-wait-ready /usr/local/bin/
sudo install -m 644 contrib/rim/zellostream.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable zellostream.service
```

Log out and back in so the group change applies. This keys the radio for one second:

```
python3 contrib/rim/rim_ptt.py on; sleep 1; python3 contrib/rim/rim_ptt.py off
```

Add these to `config.json`, along with your Zello settings:

```
"input_pulse_name": "alsa_input.usb-C-Media_Electronics_Inc._USB_PnP_Sound_Device-00.mono-fallback",
"output_pulse_name": "alsa_output.usb-C-Media_Electronics_Inc._USB_PnP_Sound_Device-00.analog-stereo",
"audio_input_sample_rate": 48000,
"audio_output_sample_rate": 48000,
"audio_output_volume": 0.4,
"usb_buzz_cancel": true,
"radio_tx_highpass_hz": 300,
"ptt_on_command": ["/usr/bin/python3", "/home/pi/zellostream/contrib/rim/rim_ptt.py", "on"],
"ptt_off_command": ["/usr/bin/python3", "/home/pi/zellostream/contrib/rim/rim_ptt.py", "off"],
"ptt_off_delay": 0,
"playback_buffer_ms": 400,
"ptt_lead_in_ms": 500,
"ptt_tail_ms": 100
```

Use list_devices_pulseaudio.py to confirm the device names. The buzz canceller also needs PulseAudio itself to run at 48 kHz. Put this in `~/.config/pulse/daemon.conf`, then run `systemctl --user restart pulseaudio`:

```
default-sample-rate = 48000
alternate-sample-rate = 48000
```

If more than one radio gateway shares the Zello channel, also add these so the gateways don't echo each other:

```
"vox_mute_during_playback": true,
"vox_holdoff_ms": 1500,
"vox_attack_ms": 150,
"min_incoming_ms": 300
```

Then start it with `sudo systemctl start zellostream.service`.

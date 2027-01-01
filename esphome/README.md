# ESPHome-configuratie

| Bestand | Inhoud |
|---|---|
| `ceiling-node.yaml` | Volledige node |
| `co2.yaml` | Extra voor de nodes met SCD40 |
| `bluetooth-proxy.yaml` | Optionele Bluetooth-proxy |
| `statusled.yaml` | Losse proef van de statusled |

Kopieer `secrets.example.yaml` naar `secrets.yaml` en vul je eigen waarden in. Een extra bestand voeg je toe met `packages:`.

Gecompileerd met ESPHome 2026.12.2 op 01/01/2027 (v4.10; v4.11 verandert niets aan de firmware). **Nog niet op hardware getest.**

## Geheugen (gemeten bij het compileren van v4.9; v4.10 zonder CO2: 1,53 MB en 129 kB)

| | Programma (van 8,1 MB per OTA-partitie) | Vast intern geheugen (van 342 kB) |
|---|---|---|
| Alles, met CO2 | 1,53 MB (19 %) | 127 kB (37 %) |
| Idem, met Bluetooth-proxy | 1,91 MB (24 %) | 160 kB (47 %) |

Tijdens het draaien komt daar nog geheugen bij voor wifi, audio en het wekwoord. Dat is niet gemeten; de sensors "Vrij intern geheugen" en "Vrij PSRAM" tonen het op het prototype.

## Onderdelen en ESPHome

| Onderdeel | ESPHome-component |
|---|---|
| SHT40 | `sht4x` |
| SPA06-003 | `spa06_i2c` |
| LTR-303ALS | `ltr_als_ps`, type ALS |
| SCD40 | `scd4x` |
| MP34DT05-A | `i2s_audio` microfoon, `pdm: true` |
| MAX98357A | `i2s_audio` luidspreker |
| WS2812B | `esp32_rmt_led_strip` |
| MLT-8530 | `ledc` en `rtttl` |
| IR-leds, IRM-H638T | `remote_transmitter`, `remote_receiver` |
| HC-SR501, rookmelder, sirene | `gpio` |
| Noodlicht, statusled | `ledc`, `monochromatic` |
| Voedingsspanning | `adc` |
| Netspanning aanwezig | `homeassistant` binary sensor, zie onder |

## Stroomuitval via Home Assistant

De voeding hangt achter de UPS, dus de node merkt niet zelf dat de netspanning wegvalt. Ze volgt de entiteit uit de substitutie `netspanning` (standaard `binary_sensor.netspanning`): **aan = netspanning aanwezig, uit = de UPS werkt op batterij**.

- Deze entiteit bestaat nog niet. Koppel daarvoor de UPS aan Home Assistant (bijvoorbeeld met NUT) en maak er een template-sensor van.
- Heeft de node nog geen toestand gekregen (de entiteit bestaat niet of is onbekend), dan gaat ze uit van normale werking.
- Wordt de entiteit later onbekend, dan houdt de node de laatste toestand aan. Maak de template-sensor dus zo dat hij dan "aan" geeft.
- Start een node tijdens de uitval opnieuw op, dan krijgt ze de toestand vanzelf opnieuw binnen zodra HA verbonden is.
- Valt Home Assistant zelf uit, dan houdt de node de laatste toestand aan. Het noodlicht gaat dan niet vanzelf aan.

## Conflicten

| Conflict | Oplossing |
|---|---|
| Zoemer verandert de PWM-frequentie van een led op dezelfde timer | Vaste LEDC-kanalen 0, 2 en 4 |
| ESPHome herstart standaard na 15 min zonder Home Assistant of wifi, ook tijdens een alarm | `reboot_timeout: 0s` |
| PDM-microfoon werkt enkel op I2S-poort 0 | Luidspreker op een eigen I2S-bus |
| Bluetooth-proxy en spraak delen radio en intern geheugen | Standaard uit; eerst op één node testen |
| Geen echo-onderdrukking: wekwoord werkt slecht terwijl de luidspreker speelt | Hardware met één microfoon; beperking aanvaarden |
| IR-ontvanger ziet de eigen IR-zender | Codes inleren terwijl de node niet zendt |
| Op USB alleen is er geen 13,8 V: de node meldt "Voedingsspanning te laag" | Normaal bij testen op de werktafel |
| RGB-leds namen het RMT-geheugen van de IR-zender in | `rmt_symbols: 96` bij de RGB-leds |

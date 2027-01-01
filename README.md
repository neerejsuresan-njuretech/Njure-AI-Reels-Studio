# Njure AI Reels Studio

A cloud-ready Malayalam + English short-video studio built around [MoneyPrinterTurbo](https://github.com/harry0703/MoneyPrinterTurbo).

## Product direction
- Create 9:16 Instagram Reels from a topic or custom script.
- Malayalam, English, and mixed-language content.
- Configurable duration, voice, subtitle style, and visual keywords.
- Review script and footage selections before rendering.
- Export MP4 and caption/hashtags for Instagram.

## Architecture
This repository contains the product layer and deployment configuration. MoneyPrinterTurbo remains the upstream video-generation engine; upstream code is not copied or modified here.

## Deployment
The first milestone establishes the cloud service shell. Configure API credentials as environment secrets in the deployment platform; never commit keys.

## Status
Initial scaffold: health endpoint, responsive creation dashboard, and cloud container. The rendering adapter and provider credentials are the next integration milestone.

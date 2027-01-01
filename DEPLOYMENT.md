# Cloud deployment setup

The repository is prepared to deploy to Google Cloud Run in **asia-south1 (Mumbai)** using GitHub Actions and Workload Identity Federation. No service-account JSON key is stored in this repository.

## One-time Google Cloud setup

1. Select or create a Google Cloud project and enable billing.
2. Enable the Cloud Run, Cloud Build, Artifact Registry, IAM Credentials, and Security Token Service APIs.
3. Create a Secret Manager secret named `gemini-api-key`; add your Gemini API key as its value.
4. Create a runtime service account for Cloud Run and grant it Secret Manager Secret Accessor on `gemini-api-key`.
5. Create a dedicated deploy service account. Grant it the permissions required to build and deploy Cloud Run services and act as the runtime service account.
6. Configure Workload Identity Federation for GitHub Actions. Restrict the provider condition to repository `neerejsuresan-njuretech/Njure-AI-Reels-Studio` and grant that identity `roles/iam.workloadIdentityUser` on the deploy service account.
7. In GitHub repository Settings → Secrets and variables → Actions, add:
   - `GCP_PROJECT_ID`: Google Cloud project ID
   - `GCP_WORKLOAD_IDENTITY_PROVIDER`: full provider resource name
   - `GCP_SERVICE_ACCOUNT`: deploy service-account email
   - `GCP_RUNTIME_SERVICE_ACCOUNT`: Cloud Run runtime service-account email
8. Configure the Cloud Run service's runtime service account and ensure it can access the Gemini secret. The workflow references Secret Manager secret `gemini-api-key`.

## Deployment

After the three GitHub Actions secrets and Google Cloud IAM/Secret Manager setup are complete, every push to `main` deploys the container to Cloud Run in Mumbai. You can also run the workflow manually from the Actions tab.

## Important current limitations

- The current repository is a starter dashboard plus a Gemini voiceover endpoint. It is **not yet a complete Reel rendering pipeline**.
- HyperFrames must be installed in a supported coding environment with `npx hyperframes skills update`; this GitHub-hosted workflow does not install or run the local HyperFrames agent skill.
- WAN video generation is not connected yet. No WAN API provider or credential has been selected/configured.
- The app currently stores generated WAV files in the container filesystem. Cloud Run's local filesystem is ephemeral, so production audio persistence should be moved to Cloud Storage before relying on saved voiceovers.
- The Gemini TTS model is set to `gemini-2.5-flash-preview-tts` as a deployment default; confirm model availability for your Google AI account before production use.

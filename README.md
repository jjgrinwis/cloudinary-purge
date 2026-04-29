# cloudinary-purge

A Python utility for permanently deleting Cloudinary video assets by `public_id` using the [Admin API](https://cloudinary.com/documentation/admin_api). It deletes assets in batches of up to 100 and simultaneously issues CDN cache invalidations so deleted assets stop being served immediately.

---

## Prerequisites

- Python 3.14+
- [uv](https://docs.astral.sh/uv/) package manager
- A Cloudinary account with API access (API key + secret)

---

## Setup

```bash
# Install dependencies
uv sync
```

Set the required environment variables before running:

```bash
export CLOUDINARY_CLOUD_NAME=your_cloud_name
export CLOUDINARY_API_KEY=your_api_key
export CLOUDINARY_API_SECRET=your_api_secret
```

You can find these values on the **API Keys** page of the [Cloudinary Console Settings](https://console.cloudinary.com/settings/api-keys). Alternatively, Cloudinary also supports a single `CLOUDINARY_URL` environment variable in the format `cloudinary://api_key:api_secret@cloud_name` — see the [Python SDK configuration docs](https://cloudinary.com/documentation/python_configuration_tutorial) for details.

---

## Usage

1. Open `main.py` and populate `PUBLIC_IDS` with the `public_id` values of the videos you want to delete:

   ```python
   PUBLIC_IDS = [
       "folder/subfolder/video-name",
       "another/video",
   ]
   ```

2. Run the script:

   ```bash
   uv run main.py
   ```

3. The script prints a per-batch summary and a final total:

   ```
   Batch done — deleted: 2, failed/not found: 0

   Total deleted: 2
   ```

---

## How it works

### Configuration

`cloudinary.config()` reads credentials from the three environment variables and initialises the SDK globally. All subsequent API calls use this configuration automatically. See the [Python SDK docs](https://cloudinary.com/documentation/django_integration) for all available configuration options.

### Batching

The [Admin API `delete_resources` endpoint](https://cloudinary.com/documentation/admin_api#delete_resources) accepts **at most 100 `public_id` values per call**. The `chunks()` generator splits `PUBLIC_IDS` into slices of up to 100, so the script scales to arbitrarily large lists without hitting that limit.

### Deletion

Each batch calls:

```python
cloudinary.api.delete_resources(
    batch,
    resource_type="video",
    invalidate=True,
)
```

- **`resource_type="video"`** — targets video assets. The default is `"image"`, so this parameter is required for video content. Other valid values are `"raw"` and `"auto"`. See [Delete assets](https://cloudinary.com/documentation/delete_assets) for the full reference.
- **`invalidate=True`** — after removing the asset from storage, Cloudinary sends a CDN cache purge request so the video stops being served from edge nodes. Without this flag, a deleted asset can remain accessible via its delivery URL until the CDN TTL expires (which can take up to an hour). See [Invalidate cached assets](https://cloudinary.com/documentation/invalidate_cached_media_assets_on_the_cdn).

> **Note:** CDN invalidation usually propagates within seconds to a few minutes, but can take up to an hour in edge cases.

### Response handling

The API response contains a `deleted` dictionary mapping each `public_id` to its outcome (`"deleted"` or another status string) and optionally a `not_found` list. The script separates successes from failures and prints a summary at the end.

---

## If backups are enabled

Cloudinary can automatically back up every uploaded original asset to cloud storage. If your account has backups enabled, **deleting an asset does not destroy the backup** — you can restore it later.

### Check whether backups are enabled

Go to **Console → Settings → Upload** and look for the **Backup** toggle, or check your plan details. See [How to Enable Automatic File Backups](https://support.cloudinary.com/hc/en-us/articles/360029234052-How-to-Enable-Automatic-File-Backups-in-your-Cloudinary-Account) for details.

### Restoring a deleted asset

If you deleted assets by mistake and backups are on, you can restore them:

**Via the Media Library (no code required):**

1. Open the [Cloudinary Media Library](https://console.cloudinary.com/media_library).
2. Filter by **Status → Deleted**.
3. Select the assets and choose **Restore**.

See [Retrieving assets from backup via the Management Console](https://support.cloudinary.com/hc/en-us/articles/360029968951-Retrieving-Images-Videos-and-Other-Assets-from-Backup-with-Cloudinary-s-Management-Console).

**Programmatically via the Admin API:**

First, find the deleted assets by searching with `status=deleted`:

```python
import cloudinary.search

results = cloudinary.search.Search().expression("status=deleted AND resource_type=video").execute()
```

Then restore by `public_id`:

```python
cloudinary.api.restore(["folder/video-name", "another/video"])
```

Full reference: [Backups and Version Management](https://cloudinary.com/documentation/backups_and_version_management) and [How can I restore deleted assets?](https://support.cloudinary.com/hc/en-us/articles/21098497699858-How-can-I-restore-deleted-assets)

### Permanently removing the backup copy

If you want to delete the asset *and* its backup permanently (no recovery possible), you need to do so from within the backup storage bucket directly (e.g. S3 or GCS). Cloudinary's `delete_resources` call does not touch the backup storage. Consult your account's backup storage configuration in **Console → Settings → Upload → Backup**.

---

## Rate limits

The Admin API is rate-limited. For deleting a small number of assets ad-hoc, the [Upload API `destroy` method](https://cloudinary.com/documentation/image_upload_api_reference#destroy_method) is an alternative with a higher rate limit. For large bulk operations (storage cleanups, removing entire feature sets), the Admin API batching approach used here is preferred.

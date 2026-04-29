#!/usr/bin/env python3
"""Delete Cloudinary video assets by public_id."""

import os
import cloudinary
import cloudinary.api

# Configure via environment variables:
#   CLOUDINARY_CLOUD_NAME, CLOUDINARY_API_KEY, CLOUDINARY_API_SECRET
cloudinary.config(
    cloud_name=os.environ["CLOUDINARY_CLOUD_NAME"],
    api_key=os.environ["CLOUDINARY_API_KEY"],
    api_secret=os.environ["CLOUDINARY_API_SECRET"],
)

# example public_id: "demo/m/6f2a9ec341205b35/original/video"
PUBLIC_IDS = ["demo/m/6f2a9ec341205b35/original/video"]

# Cloudinary allows up to 100 public_ids per delete call
BATCH_SIZE = 100


def chunks(lst, n):
    for i in range(0, len(lst), n):
        yield lst[i : i + n]


def main():
    if not PUBLIC_IDS:
        print("No public_ids defined. Edit PUBLIC_IDS in this script.")
        return

    total_deleted = 0
    total_failed = []

    for batch in chunks(PUBLIC_IDS, BATCH_SIZE):
        result = cloudinary.api.delete_resources(
            batch,
            resource_type="video",
            invalidate=True,
        )
        deleted = [
            pid
            for pid, status in result.get("deleted", {}).items()
            if status == "deleted"
        ]
        failed = [
            pid
            for pid, status in result.get("deleted", {}).items()
            if status != "deleted"
        ]
        not_found = (
            list(result.get("not_found", {}).keys()) if "not_found" in result else []
        )

        total_deleted += len(deleted)
        total_failed.extend(failed + not_found)

        print(
            f"Batch done — deleted: {len(deleted)}, failed/not found: {len(failed + not_found)}"
        )

    print(f"\nTotal deleted: {total_deleted}")
    if total_failed:
        print(f"Failed / not found ({len(total_failed)}):")
        for pid in total_failed:
            print(f"  {pid}")


if __name__ == "__main__":
    main()

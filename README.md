# Employee Management System

A desktop app for Windows 10/11. No Python or database server is needed.

## Install
1. Download **EMS-Setup.exe** from the Releases page.
2. Run it. If Windows shows "Windows protected your PC", choose **More info > Run anyway**.
3. On first launch, create the Admin account.
4. Add departments and designations, then employees, then user accounts (link Employee logins to an employee).

Roles: Admin has everything. HR Manager has everything except user accounts, settings and deleting payroll. Employees see their own records, announcements and notifications.

## Your data
Data is stored on this computer only, in `%LOCALAPPDATA%\\EMS\\ems.db`, and is kept when you update or uninstall. Copy that file to back it up. It is not encrypted.

Data from the earlier MySQL version is not moved over.

## Run from source
    py -m pip install -r requirements.txt
    py main.py

## Publish a new version
Push a tag such as `v1.0.0`. GitHub builds the installer and attaches it to a release.

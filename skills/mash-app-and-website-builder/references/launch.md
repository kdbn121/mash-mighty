# Launch

Store rules below were read on 2 January 2027. They change: check the two official pages before every first release.
Apple: https://developer.apple.com/news/upcoming-requirements/ and Google: https://support.google.com/googleplay/android-developer/answer/11926878

## Before any launch
- [ ] `B plan P`: nothing under "Before launch"
- [ ] `B audit FOLDER`: no FIX
- [ ] `B look`: no FIX, and you looked at the pictures
- [ ] Somebody who never saw it does the main job alone. Watch and say nothing
- [ ] Forms and sign in tried with the real server, also with wrong input and without a network
- [ ] Privacy page true, contact works, version raised

## Website or web app on normal hosting
1. `B pack P/site` (or `P/webapp`) makes `Name-site-v1.00.zip`.
2. In the file manager of the hosting: save a copy of what is there now.
3. Upload the zip into the folder of the domain (often `public_html`), extract, delete the zip.
4. `.htaccess` must be there too: switch on "show hidden files". It sets safety headers and the 404 page.
5. Open the https address on a phone. Send one test form. A web app only installs over https.
6. Add the address to Google Search Console and send `sitemap.xml`.

Give the user these steps in small portions, and do not upload without their yes.

## Google Play
- New apps and updates must target **Android 16 (API 36)** since 31 August 2026. It goes up every year.
- A **personal** account made after 13 November 2023 needs a closed test with **12 testers for 14 days without a break** before it may publish. Plan these two weeks. Company accounts are not asked for this, but the company is checked.
- Upload an `.aab`, not an `.apk`. Let Google keep the signing key, and keep your upload key and its password in two safe places.
- Fill in: data safety, content rating, target age, privacy address, and a web address where people can delete their account.

## App Store
- Since 28 April 2026: built with **Xcode 26** and the iOS 26 SDK or newer.
- From **April 2027: the iOS 27 SDK**, and the app must target iOS 15 or later. Cloud builds: choose the matching build image.
- Needs a paid developer account. TestFlight first.
- Common reasons for a no: crash at the start, no test account in the review notes, sign up without deleting the account, permission texts that do not say why, a website in a wrapper, missing privacy answers.

## Build
| | Android | iPhone |
|---|---|---|
| Expo | `npx eas-cli@latest build -p android` | `npx eas-cli@latest build -p ios` (no Mac) |
| Flutter | `flutter build appbundle` | `flutter build ipa` (Mac or cloud) |

The app id (`com.company.app`) can never change after the first upload. Choose it with the user.

## After
Put it out to 10% first, then more. Watch crashes for three days (Sentry, Crashlytics). Read every review in the first month and answer. Write down what changed in words people understand: "You can now move a booking", not "Bug fixes".

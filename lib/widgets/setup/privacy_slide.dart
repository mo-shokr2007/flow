import "package:flow/l10n/extensions.dart";
import "package:flow/theme/theme.dart";
import "package:flutter/material.dart";

class PrivacySlide extends StatelessWidget {
  const PrivacySlide({super.key});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: .start,
          children: [
            const Spacer(),
            Center(
              child: Image.asset(
                "assets/images/masareef_private.png",
                width: 200.0,
                height: 200.0,
                fit: BoxFit.contain,
              ),
            ),
            const Spacer(),
            Text(
              "setup.slides.privacy".t(context),
              style: context.textTheme.displayMedium?.copyWith(
                color: context.colorScheme.primary,
              ),
            ),
            const SizedBox(height: 8.0),
            Text(
              "setup.slides.privacy.description".t(context),
              style: context.textTheme.bodyLarge,
            ),
            const SizedBox(height: 16.0),
          ],
        ),
      ),
    );
  }
}

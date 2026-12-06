import "package:flow/l10n/extensions.dart";
import "package:flow/theme/theme.dart";
import "package:flutter/material.dart";

class FossSlide extends StatelessWidget {
  const FossSlide({super.key});

  @override
  Widget build(BuildContext context) {
    return SafeArea(
      child: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: .start,
          mainAxisSize: MainAxisSize.min,
          children: [
            const Spacer(),
            Center(
              child: Image.asset(
                "assets/images/masareef_open.png",
                width: 200.0,
                height: 200.0,
                fit: BoxFit.contain,
              ),
            ),
            const Spacer(),
            Text(
              "setup.slides.foss.title".t(context),
              style: context.textTheme.displayMedium?.copyWith(
                color: context.colorScheme.primary,
              ),
            ),
            const SizedBox(height: 8.0),
            Text.rich(
              TextSpan(
                style: context.textTheme.bodyLarge,
                children: [
                  TextSpan(
                    text: "setup.slides.foss.description".t(context),
                    style: context.textTheme.bodyLarge,
                  ),
                  const TextSpan(text: " "),
                ],
              ),
            ),
            const SizedBox(height: 16.0),
          ],
        ),
      ),
    );
  }
}

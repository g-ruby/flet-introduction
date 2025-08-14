import 'dart:convert';
import 'package:collection/collection.dart';
import 'package:flet/flet.dart';
// ВИПРАВЛЕНО: Правильний імпорт основного пакету
import 'package:flutter/material.dart'; 
import 'package:introduction_screen/introduction_screen.dart' as intro;

// --- ЛОКАЛЬНІ HELPER-ФУНКЦІЇ ДЛЯ ПАРСИНГУ ---

FontWeight? _parseFontWeight(String? value) {
  if (value == null) return null;
  const Map<String, FontWeight> weights = {
    "normal": FontWeight.normal, "bold": FontWeight.bold,
    "w100": FontWeight.w100, "w200": FontWeight.w200, "w300": FontWeight.w300,
    "w400": FontWeight.w400, "w500": FontWeight.w500, "w600": FontWeight.w600,
    "w700": FontWeight.w700, "w800": FontWeight.w800, "w900": FontWeight.w900,
  };
  return weights[value];
}

TextStyle? _parseTextStyle(Map<String, dynamic>? data, BuildContext context) {
    if (data == null) return null;
    return TextStyle(
        fontSize: (data["size"] as num?)?.toDouble(),
        fontWeight: _parseFontWeight(data["weight"] as String?),
        color: HexColor.fromString(Theme.of(context), data["color"] as String? ?? ""),
    );
}

Size? _parseSize(dynamic value) {
  if (value is Map) {
    final w = value['width'] as num?;
    final h = value['height'] as num?;
    if (w != null && h != null) {
      return Size(w.toDouble(), h.toDouble());
    }
  }
  return null;
}

ShapeBorder _parseShapeBorder(Map<String, dynamic>? data) {
    if (data == null) {
        return const RoundedRectangleBorder(
            borderRadius: BorderRadius.all(Radius.circular(25.0)),
        );
    }
    switch (data["type"] as String?) {
        case "rounded_rectangle":
            return RoundedRectangleBorder(
                borderRadius: BorderRadius.all(
                    Radius.circular((data["radius"] as num? ?? 25.0).toDouble())
                ),
            );
        case "circle":
            return const CircleBorder();
        default:
            return const RoundedRectangleBorder(
                borderRadius: BorderRadius.all(Radius.circular(25.0)),
            );
    }
}

Curve _getAnimationCurve(String? curveName) {
  switch (curveName) {
    case "easeIn": return Curves.easeIn;
    case "easeOut": return Curves.easeOut;
    case "easeInOut": return Curves.easeInOut;
    case "bounceIn": return Curves.bounceIn;
    case "bounceOut": return Curves.bounceOut;
    case "elasticIn": return Curves.elasticIn;
    case "linear": default: return Curves.linear;
  }
}

// --- ГОЛОВНИЙ ВІДЖЕТ ---

class FletIntroductionScreenControl extends StatefulWidget {
  final Control? parent;
  final Control control;
  final List<Control> children;
  final FletControlBackend backend;

  const FletIntroductionScreenControl({
    super.key,
    required this.parent,
    required this.control,
    required this.children,
    required this.backend,
  });

  @override
  State<FletIntroductionScreenControl> createState() =>
      _FletIntroductionScreenControlState();
}

class _FletIntroductionScreenControlState
    extends State<FletIntroductionScreenControl> {
  final _introKey = GlobalKey<intro.IntroductionScreenState>();

  @override
  void initState() {
    super.initState();
    widget.backend.subscribeMethods(widget.control.id, _handleMethods);
  }

  @override
  void dispose() {
    widget.backend.unsubscribeMethods(widget.control.id);
    super.dispose();
  }

  Future<String?> _handleMethods(String methodName, Map<String, String> args) async {
    switch (methodName) {
      case "go_to_page":
        final page = int.tryParse(args['page'] ?? '');
        if (page != null) {
          _introKey.currentState?.animateScroll(page);
        }
        break;
    }
    return null;
  }

  @override
  Widget build(BuildContext context) {
    debugPrint("Building FletIntroductionScreenControl...");
    
    Widget? createFletWidget(String? controlId) {
        if (controlId == null) {
            return null;
        }
        final control = widget.children.firstWhereOrNull((c) => c.id == controlId);
        if (control != null) {
            return createControl(widget.control, control.id, widget.control.isDisabled);
        }
        return null;
    }

    final pagesData = widget.control.attrString("pages", "[]")!;
    final pagesList = json.decode(pagesData) as List;

    final pages = pagesList.map<intro.PageViewModel>((p) {
      final pageData = p as Map<String, dynamic>;
      
      final titleStyle = _parseTextStyle(pageData["title_style"] as Map<String, dynamic>?, context);
      final bodyStyle = _parseTextStyle(pageData["body_style"] as Map<String, dynamic>?, context);
      
      return intro.PageViewModel(
        title: pageData["title"] as String?,
        body: pageData["body"] as String?,
        image: createFletWidget(pageData["image_id"] as String?),
        footer: createFletWidget(pageData["footer_id"] as String?),
        decoration: intro.PageDecoration(
          titleTextStyle: titleStyle ?? const TextStyle(fontSize: 28.0, fontWeight: FontWeight.bold),
          bodyTextStyle: bodyStyle ?? const TextStyle(fontSize: 18.0),
        ),
        reverse: pageData["reverse"] ?? false,
      );
    }).toList();

    final showSkipButton = widget.control.attrBool("showSkipButton", false)!;

    final dotsDecoratorData = json.decode(widget.control.attrString("dotsDecorator", "{}")!) as Map<String, dynamic>;
    final activeShape = _parseShapeBorder(dotsDecoratorData["active_shape"] as Map<String, dynamic>?);
    
    final dotsDecorator = intro.DotsDecorator(
        size: _parseSize(dotsDecoratorData["size"]) ?? const Size(10.0, 10.0),
        activeSize: _parseSize(dotsDecoratorData["active_size"]) ?? const Size(22.0, 10.0),
        color: HexColor.fromString(Theme.of(context), dotsDecoratorData["color"] as String? ?? "") ?? const Color(0xFFBDBDBD),
        activeColor: HexColor.fromString(Theme.of(context), dotsDecoratorData["active_color"] as String? ?? "") ?? Theme.of(context).primaryColor,
        activeShape: activeShape,
    );

    final curve = _getAnimationCurve(widget.control.attrString("curve"));
    final doneText = widget.control.attrString("doneText", "Done")!;
    final skipText = widget.control.attrString("skipText", "Skip")!;
    final nextText = widget.control.attrString("nextText", "Next")!;
    
    return constrainedControl(
      context,
      intro.IntroductionScreen(
        key: _introKey,
        pages: pages,
        onDone: () => widget.backend.triggerControlEvent(widget.control.id, "done"),
        onSkip: () => widget.backend.triggerControlEvent(widget.control.id, "skip"),
        showSkipButton: showSkipButton,
        done: Text(doneText, style: const TextStyle(fontWeight: FontWeight.w600)),
        skip: Text(skipText, style: const TextStyle(fontWeight: FontWeight.w600)),
        next: Text(nextText, style: const TextStyle(fontWeight: FontWeight.w600)),
        curve: curve,
        dotsDecorator: dotsDecorator,
      ),
      widget.parent,
      widget.control
    );
  }
}
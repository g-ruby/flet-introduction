import json
from enum import Enum
from typing import Any, Dict, List, Optional

from flet.core.constrained_control import ConstrainedControl
from flet.core.control import Control, OptionalNumber
from flet.core.ref import Ref

class AnimationCurve(Enum):
    EASE_IN = "easeIn"
    EASE_OUT = "easeOut"
    EASE_IN_OUT = "easeInOut"
    LINEAR = "linear"
    BOUNCE_IN = "bounceIn"
    BOUNCE_OUT = "bounceOut"
    ELASTIC_IN = "elasticIn"

class PageViewModel:
    """
    A data class representing a single page.
    Accepts ft.Image as a control.
    """
    def __init__(
        self,
        title: str,
        body: str,
        # ПОВЕРНУЛИ: тепер це Control, а не рядок
        image: Optional[Control] = None,
        footer: Optional[Control] = None,
        title_style: Optional[Dict] = None,
        body_style: Optional[Dict] = None,
        decoration: Optional[Dict] = None,
        reverse: Optional[bool] = None,
    ):
        self.title = title
        self.body = body
        self.image = image # ПОВЕРНУЛИ
        self.footer = footer
        self.title_style = title_style
        self.body_style = body_style
        self.decoration = decoration
        self.reverse = reverse

    def _to_dict(self):
        return {
            "title": self.title,
            "body": self.body,
            # ПОВЕРНУЛИ: передаємо ID віджета зображення
            "image_id": self.image.uid if self.image else None,
            "footer_id": self.footer.uid if self.footer else None,
            "title_style": self.title_style,
            "body_style": self.body_style,
            "decoration": self.decoration,
            "reverse": self.reverse,
        }
    
    def _get_children(self):
        children = []
        if self.image:
            children.append(self.image)
        if self.footer:
            children.append(self.footer)
        return children
class IntroductionScreen(ConstrainedControl):
    """
    A Flet control that wraps the `introduction_screen` package.
    """
    def __init__(
        self,
        pages: Optional[List[PageViewModel]] = None,
        ref: Optional[Ref] = None,
        # Flet props
        expand: Optional[bool] = None,
        opacity: Optional[bool] = None,
        tooltip: Optional[str] = None,
        visible: Optional[bool] = None,
        data: Any = None,
        # IntroductionScreen specific props
        on_done=None,
        on_skip=None,
        global_header: Optional[Control] = None,
        global_footer: Optional[Control] = None,
        show_skip_button: Optional[bool] = None,
        show_back_button: Optional[bool] = None,
        show_next_button: Optional[bool] = None,
        allow_implicit_scrolling: Optional[bool] = None,
        done_text: Optional[str] = None,
        skip_text: Optional[str] = None,
        next_text: Optional[str] = None,
        back_text: Optional[str] = None,
        dots_decorator: Optional[Dict] = None,
        dots_container_decorator: Optional[Dict] = None,
        controls_padding: OptionalNumber = None,
        curve: Optional[AnimationCurve] = None,
    ):
        ConstrainedControl.__init__(self, ref=ref, expand=expand, opacity=opacity, tooltip=tooltip, visible=visible, data=data)

        self.pages = pages
        self.on_done = on_done
        self.on_skip = on_skip
        self.global_header = global_header
        self.global_footer = global_footer
        self.show_skip_button = show_skip_button
        self.show_back_button = show_back_button
        self.show_next_button = show_next_button
        self.allow_implicit_scrolling = allow_implicit_scrolling
        self.done_text = done_text
        self.skip_text = skip_text
        self.next_text = next_text
        self.back_text = back_text
        self.dots_decorator = dots_decorator
        self.dots_container_decorator = dots_container_decorator
        self.controls_padding = controls_padding
        self.curve = curve

    def _get_control_name(self):
        return "flet_introduction"

    def _get_children(self):
        children = []
        if self.global_header:
            children.append(self.global_header)
        if self.global_footer:
            children.append(self.global_footer)
        if self.pages:
            for page in self.pages:
                children.extend(page._get_children())
        return children

    def before_update(self):
        super().before_update()
        pages_data = [p._to_dict() for p in self.pages] if self.pages else []
        self._set_attr_json("pages", pages_data)
        self._set_attr("globalHeaderId", self.global_header.uid if self.global_header else None)
        self._set_attr("globalFooterId", self.global_footer.uid if self.global_footer else None)
        # Всі інші властивості будуть встановлені через їх setter'и

    async def go_to_page(self, page_index: int):
        await self.invoke_method_async("go_to_page", {"page": str(page_index)})

    # Event handlers
    @property
    def on_done(self): return self._get_event_handler("done")
    @on_done.setter
    def on_done(self, handler): self._add_event_handler("done", handler)

    @property
    def on_skip(self): return self._get_event_handler("skip")
    @on_skip.setter
    def on_skip(self, handler): self._add_event_handler("skip", handler)

    # Properties
    @property
    def pages(self) -> Optional[List[PageViewModel]]: return self.__pages
    @pages.setter
    def pages(self, value: Optional[List[PageViewModel]]): self.__pages = value if value is not None else []
    
    @property
    def global_header(self) -> Optional[Control]: return self.__global_header
    @global_header.setter
    def global_header(self, value: Optional[Control]): self.__global_header = value

    @property
    def global_footer(self) -> Optional[Control]: return self.__global_footer
    @global_footer.setter
    def global_footer(self, value: Optional[Control]): self.__global_footer = value
    
    @property
    def show_skip_button(self) -> Optional[bool]: return self._get_attr("showSkipButton", data_type="bool", def_value=False)
    @show_skip_button.setter
    def show_skip_button(self, value: Optional[bool]): self._set_attr("showSkipButton", value)
    
    @property
    def show_back_button(self) -> Optional[bool]: return self._get_attr("showBackButton", data_type="bool", def_value=False)
    @show_back_button.setter
    def show_back_button(self, value: Optional[bool]): self._set_attr("showBackButton", value)

    @property
    def show_next_button(self) -> Optional[bool]: return self._get_attr("showNextButton", data_type="bool", def_value=True)
    @show_next_button.setter
    def show_next_button(self, value: Optional[bool]): self._set_attr("showNextButton", value)

    @property
    def allow_implicit_scrolling(self) -> Optional[bool]: return self._get_attr("allowImplicitScrolling", data_type="bool", def_value=False)
    @allow_implicit_scrolling.setter
    def allow_implicit_scrolling(self, value: Optional[bool]): self._set_attr("allowImplicitScrolling", value)

    @property
    def done_text(self) -> Optional[str]: return self._get_attr("doneText")
    @done_text.setter
    def done_text(self, value: Optional[str]): self._set_attr("doneText", value)

    @property
    def skip_text(self) -> Optional[str]: return self._get_attr("skipText")
    @skip_text.setter
    def skip_text(self, value: Optional[str]): self._set_attr("skipText", value)
    
    @property
    def next_text(self) -> Optional[str]: return self._get_attr("nextText")
    @next_text.setter
    def next_text(self, value: Optional[str]): self._set_attr("nextText", value)

    @property
    def back_text(self) -> Optional[str]: return self._get_attr("backText")
    @back_text.setter
    def back_text(self, value: Optional[str]): self._set_attr("backText", value)

    @property
    def dots_decorator(self) -> Optional[Dict]: return self._get_attr("dotsDecorator")
    @dots_decorator.setter
    def dots_decorator(self, value: Optional[Dict]): self._set_attr_json("dotsDecorator", value)

    @property
    def dots_container_decorator(self) -> Optional[Dict]: return self._get_attr("dotsContainerDecorator")
    @dots_container_decorator.setter
    def dots_container_decorator(self, value: Optional[Dict]): self._set_attr_json("dotsContainerDecorator", value)

    @property
    def controls_padding(self) -> OptionalNumber: return self._get_attr("controlsPadding")
    @controls_padding.setter
    def controls_padding(self, value: OptionalNumber): self._set_attr("controlsPadding", value)

    @property
    def curve(self) -> Optional[AnimationCurve]: return self._get_attr("curve")
    @curve.setter
    def curve(self, value: Optional[AnimationCurve]): self._set_attr("curve", value.value if isinstance(value, AnimationCurve) else value)
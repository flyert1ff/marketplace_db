"""Содержит форму публикации отзыва покупателя на товар"""

from django import forms

from shop.constants.domain import DomainBounds
from shop.constants.review import ReviewLabels


class ReviewForm(forms.Form):
    """Описывает форму оценки и комментария к товару"""

    rating = forms.TypedChoiceField(
        choices=[
            (score, ReviewLabels.SCORE_FMT.format(score=score))
            for score in range(DomainBounds.REVIEW_RATING_MAX, DomainBounds.REVIEW_RATING_MIN - 1, -1)
        ],
        coerce=int,
        label=ReviewLabels.RATING,
    )
    comment = forms.CharField(
        required=False,
        label=ReviewLabels.COMMENT,
        widget=forms.Textarea(attrs={'rows': ReviewLabels.TEXTAREA_ROW}),
    )
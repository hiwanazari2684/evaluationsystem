# def create_academic_term(title, start_date, end_date):

from django.db import transaction
from jsonschema import ValidationError

from academics.models import ClassCourse, CourseEnrollment, EvaluationCriteria

@transaction.atomic
def create_class(*,course, term, name, instructor=None):
   if instructor.role != 'instructor':
       raise ValueError("مدرس باید نقش 'استاد' داشته باشد.")
   if not term.is_active:
        raise ValueError("دوره تحصیلی باید فعال باشد.")
   class_course = ClassCourse.objects.create(course=course, term=term, name=name, instructor=instructor)
   return class_course

#در اینجا از transaction.atomic استفاده شده است تا اطمینان حاصل شود که عملیات ایجاد کلاس و ثبت نام دانشجو در کلاس به صورت اتمیک انجام می‌شود و در صورت بروز خطا، تغییرات به حالت اولیه بازگردانده می‌شوند.
@transaction.atomic
def enroll_student_in_class(*, student, class_course):
    if student.role != 'student':
        raise ValueError("دانشجو باید نقش 'دانشجو' داشته باشد.")
    if not class_course.term.is_active:
        raise ValueError("دوره تحصیلی باید فعال باشد.")
    enrollment,created=(
        CourseEnrollment.objects.get_or_create(student=student, class_course=class_course,
                                               default={'status': CourseEnrollment.Satatus.Active})
    )
    if not created:
        if enrollment.status == CourseEnrollment.Satatus.Active:
            raise ValueError("دانشجو قبلاً در این کلاس ثبت نام شده است.")
        enrollment.status = CourseEnrollment.Satatus.Active
        enrollment.save()
    return enrollment
def validate_cretiria_weights(course):
    criteria = EvaluationCriteria.objects.filter(course=course,is_active=True)
    if not criteria.exists():
        raise ValidationError("هیچ معیار ارزیابی فعالی برای این درس وجود ندارد.")
    tolal_weight = sum(c.weight for c in criteria)
    if tolal_weight != 100:
        raise ValidationError("مجموع وزن معیارهای ارزیابی باید برابر با 100 باشد.")
    return True
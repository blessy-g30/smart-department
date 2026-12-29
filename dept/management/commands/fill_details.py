from datetime import date
from django.core.management.base import BaseCommand
from dept.models import Student

DISTRICTS = ['Villupuram', 'Salem', 'Cuddalore', 'Tiruvannamalai', 'Chennai', 'Trichy']
BLOOD = ['O+', 'A+', 'B+', 'AB+', 'O-', 'B-']
PARENTS = ['Murugan K', 'Selvi R', 'Rajendran S', 'Kavitha M', 'Ganesan P', 'Lakshmi V']


class Command(BaseCommand):
    def handle(self, *args, **opts):
        for i, s in enumerate(Student.objects.order_by('id')):
            district = DISTRICTS[i % len(DISTRICTS)]
            s.phone = '90000%05d' % (10001 + i)
            s.email = s.name.lower().replace(' ', '.') + '@example.com'
            s.dob = date(2004 + i % 2, 1 + i % 12, 5 + i % 20)
            s.blood_group = BLOOD[i % len(BLOOD)]
            s.district = district
            s.address = '%d, Gandhi Street, %s' % (10 + i, district)
            s.parent_name = PARENTS[i % len(PARENTS)]
            s.parent_phone = '80000%05d' % (20001 + i)
            s.aadhaar_no = '4000%08d' % (1000 + i)
            s.emis_no = '3300%012d' % (5000 + i)
            s.umis_no = '7700%010d' % (9000 + i)
            s.save()
        self.stdout.write('Done: details filled for %d students' % Student.objects.count())
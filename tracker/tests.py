from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from .models import Application


class ApplicationListSummaryTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='applicant', password='test-password')
        self.client.force_login(self.user)

    def test_summary_counts_all_user_applications_when_filters_are_applied(self):
        for status in ('interview', 'offer', 'rejected'):
            Application.objects.create(
                user=self.user,
                company=f'{status} company',
                role='Engineer',
                status=status,
                applied_date='2026-01-01',
            )
        other_user = User.objects.create_user(username='other', password='test-password')
        Application.objects.create(
            user=other_user,
            company='Other company',
            role='Engineer',
            status='offer',
            applied_date='2026-01-01',
        )

        response = self.client.get(reverse('application_list'), {'status': 'offer'})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context['summary'],
            {'total': 3, 'interviews': 1, 'offers': 1, 'rejected': 1},
        )
        self.assertEqual(len(response.context['applications']), 1)

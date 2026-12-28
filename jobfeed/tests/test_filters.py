def test_filter_by_companies():
    jobs = [
        {'id': 1, 'title': 'Dev', 'company': 'Tech Corp', 'city': 'NY', 'experience': 'entry', 'posted_on': '2023-10-01', 'url': 'http://techcorp.com'},
        {'id': 2, 'title': 'Designer', 'company': 'Design Inc', 'city': 'SF', 'experience': 'mid', 'posted_on': '2023-10-02', 'url': 'http://designinc.com'},
        {'id': 3, 'title': 'Analyst', 'company': 'Data Co', 'city': 'CHI', 'experience': 'senior', 'posted_on': '2023-10-03', 'url': 'http://dataco.com'},
    ]

    # Test empty companies
    assert filter_by_companies(jobs, []) == []

    # Test whitespace-only companies
    assert filter_by_companies(jobs, ['   ']) == []

    # Test valid companies
    assert filter_by, companies(jobs, ['Tech Corp']) == [{'id': 1, 'title': 'Dev', 'company': 'Tech Corp', 'city': 'NY', 'experience': 'entry', 'posted_on': '2023-10-01', 'url': 'http://techcorp.com'}]

    # Test case-insensitive match
    assert filter_by_companies(jobs, ['tech corp']) == [{'id': 1, 'title': 'Dev', 'company': 'Tech Corp', 'city': 'NY', 'experience': 'entry', 'posted_on': '2023-10-01', 'url': 'http://techcorp.com'}]

    # Test missing company
    assert filter_by_companies(jobs, ['Nonexistent']) == []

    # Test non-string company
    jobs_with_non_str = [{'id': 4, 'title': 'Manager', 'company': 123, 'city': 'LA', 'experience': 'senior', 'posted_on': '2023-10-04', 'url': 'http://manager.com'}]
    assert filter_by_companies(jobs_with_non_str, ['Manager']) == []

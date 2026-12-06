package main

import "testing"

func TestParseGenreLimit(t *testing.T) {
	tests := []struct {
		name    string
		args    []string
		want    int
		wantErr bool
	}{
		{
			name: "default limit",
			args: []string{},
			want: 5,
		},
		{
			name: "valid limit",
			args: []string{"3"},
			want: 3,
		},
		{
			name:    "non-numeric limit",
			args:    []string{"abc"},
			wantErr: true,
		},
		{
			name:    "zero limit",
			args:    []string{"0"},
			wantErr: true,
		},
		{
			name:    "negative limit",
			args:    []string{"-2"},
			wantErr: true,
		},
		{
			name:    "too many arguments",
			args:    []string{"3", "4"},
			wantErr: true,
		},
	}

	for _, test := range tests {
		t.Run(test.name, func(t *testing.T) {
			got, err := parseGenreLimit(test.args)

			if test.wantErr {
				if err == nil {
					t.Error("expected an error, but received none")
				}
				return
			}

			if err != nil {
				t.Fatalf("received unexpected error: %v", err)
			}

			if got != test.want {
				t.Errorf("got %d; want %d", got, test.want)
			}
		})
	}
}
